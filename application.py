from flask import Flask, request, json, jsonify, make_response, render_template, session
from flask_cors import CORS, cross_origin
from services.web3_service import Web3Service
from utils.consts import AjiraPayStreamConsts
from services.logger_service import LoggerService
import asyncio
import traceback
from web3 import Web3
from web3.exceptions import ContractLogicError
import os
import pymysql.cursors
from services.db_service import DbService
import time
from datetime import datetime, timedelta
from functools import wraps
import jwt
from jwt.exceptions import ExpiredSignatureError
import requests
from services.graphql_service import GraphQLService
from services.wallet_service.main import WalletService
from services.mpesa_service import MpesaService
from services.api_service.api_service import ApiService
from services.ajp_presale_service import AjiraPayPresaleService
from bitcoinlib.wallets import wallet_exists, WalletError
import logging
from dotenv import load_dotenv

load_dotenv()

# create logger
logger = logging.getLogger('simple_example')
logger.setLevel(logging.DEBUG)

application = Flask(__name__)

app = application 

app.config['SECRET_KEY'] = os.environ.get('APP_SECRET_KEY')

logger_service = LoggerService()
db_service = DbService()
web3_service = Web3Service()
graphql_service = GraphQLService()
wallet_service = WalletService()
mpesa_service = MpesaService()
api_service = ApiService()
presale_service = AjiraPayPresaleService()

headers = [ 
    'Access-Control-Allow-Headers',
    'Content-Type',
    'Authorization',
    'Authentication',
    'Accept',
    'Access-Control-Allow-Credentials',
    'Access-Control-Allow-Origin',
    'mode'
]

origins=[
        'https://stream.ajirapay.finance', 
        'http://localhost:3000',
        "http://localhost:3001",
        'https://stream-interface-v2.vercel.app',
        'https://app.ajirapay.finance',
        'https://api.ajirapay.finance',
        'http://localhost:8000',
        'https://payments.ajirapay.finance',
        'https://staging.ajirapay.finance',
        'https://nanapay-flutter-app.vercel.app',
        "https://stream-interface-v3.vercel.app",
        "https://ajira-stream-v2-beta.vercel.app/",
        "https://ajira-stream-beta.vercel.app/",
        "https://dashboard.ajirapay.finance",
        "https://app.ajirapay.finance"
    ]

CORS(app, 
     allow_headers=headers, 
     supports_credentials = True, 
     origins=origins
     #resources={r"/api/*": {"origins": origins }}
) 
    
stream_types = {
    'outgoing': 'Outgoing',
    'incoming': 'Incoming'
}

stream_statuses = {
    'active': 'Streaming',
    'completed': 'Ended',
    'pending': 'Pending',
    'cancelled': 'Cancelled'
}

ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"

@app.errorhandler(403)
def forbidden(e):
    return jsonify({
        "message": "Forbidden",
        "error": str(e),
        "data": None
    }), 403

@app.errorhandler(404)
def forbidden(e):
    return jsonify({
        "message": "Endpoint Not Found",
        "error": str(e),
        "data": None
    }), 404
        
def only_when_authenticated(func):
    @wraps(func)
    def auth_required(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            token = request.headers["Authorization"].split(" ")[1]
        if not token:
            return {
                "message": "Authentication Token is missing!",
                "data": None,
                "error": "Unauthorized"
            }, 401
        try:
            jwt.decode(str(token), app.config['SECRET_KEY'], algorithms=['HS256', ])
        except ExpiredSignatureError as error:
            print(f'Unable to decode the token, error: {error}')
            return jsonify({
                'message': f'Unable to decode the token, error: {error}'
            }), 403
        except :
            return jsonify({
                'message': 'Invalid API KEY'
        }), 403

        return func(*args, **kwargs)
    return auth_required

@app.route('/get_verified', methods=['GET'])
def get_verified():
    if not session.get('auth_success_1'):
        return render_template('login.html')
    else:
        return jsonify({'message': 'Authenticated'})
    
@app.route('/login', methods=['POST'])
def login():
    if request.form['username'] and request.form['password'] == '12345':
        session['auth_success_1'] = True
        try:
            payload = {
                'sub': '4242',
                'user': request.form['username'],
                'exp': datetime.utcnow() + timedelta(days=365000, seconds=86400)
            }

            api_key = jwt.encode(payload,app.config['SECRET_KEY'])

            return jsonify({'api_key': api_key})
        
        except Exception as e:
            return jsonify({'message': 'could not establish api key'})
    else:
        make_response('Unable to verify', 403, {'WWW-Authenticate'})

@app.route('/auth', methods=['POST'])
@only_when_authenticated
def test_auth():
    return jsonify({'test auth success'})

def get_er20_contract_from_address(chain, token_address):
    return web3_service.get_token_info(
        chain=chain, 
        token_address=token_address
    )

def load_stream_contract_by_chain(chain_id):
    return web3_service.get_stream_contract_by_chain(chain_id)

def load_token_lock_contract_by_chain(chain_id):
    return web3_service.get_token_lockup_contract_by_chain(chain=chain_id)

def compare_stream_durations(start_time, stop_time, is_cancelled) -> str:
    now  = int(datetime.now().timestamp())
    start = int(start_time)
    status = ""
    stop = int(stop_time)

    try:
        if is_cancelled and is_cancelled is not None:
            status = stream_statuses['cancelled']
        else:
            if start_time is not None and stop_time is not None:
                try:
                    if start > now:
                        status = stream_statuses['pending']
                    elif now >= start and now <= stop:
                        status = stream_statuses['active']
                    elif now > stop:
                        status = stream_statuses['completed']
                except:
                    traceback.print_exc()
                    logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            else:
                status = None
        return status
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

def calculate_rate_per_second(deposit, start_time, stop_time, token_decimals):
    duration = int(stop_time) - int(start_time)
    if duration > 0: 
        rate = deposit / duration
        rate = rate / (10 ** token_decimals)
        rate = format(rate, ".4f")
    else:
        rate = 0
    return rate

def get_total_seconds_from_timestamps(start_timestamp, end_timestamp):
    start_ts = datetime.fromtimestamp(start_timestamp) #1705618075
    end_ts = datetime.fromtimestamp(end_timestamp) #1705618521

    delta = end_ts - start_ts
    total_seconds = delta.total_seconds()
    print(total_seconds)
    return total_seconds

def format_lockup_duration(seconds, granularity=2):
    result = []
    intervals = (
        ('weeks', 604800),  # 60 * 60 * 24 * 7
        ('days', 86400),    # 60 * 60 * 24
        ('hours', 3600),    # 60 * 60
        ('minutes', 60),
        ('seconds', 1),
    )
    for name, count in intervals:
        value = seconds // count
        if value:
            seconds -= value * count
            if value == 1:
                name = name.rstrip('s')
            result.append("{} {}".format(value, name))
    return ', '.join(result[:granularity])

def calculate_percentage_streamed(deposit, recipient_balance):
    if deposit and deposit > 0:
        return (recipient_balance / deposit) * 100
    else:
        return None

def handle_new_stream_creation_event(event):
    try:
        result = json.loads(Web3.toJSON(event))
        streamData = {
            'tx_hash': result['transactionHash'],
            'streamId': result['args']['streamId'],
            'sender': result['args']['sender'],
            'recipient': result['args']['recipient'],
            'tokenAddress': result['args']['tokenAddress'],
            'startTime': result['args']['startTime'],
            'stopTime': result['args']['stopTime'],
            'createdAt': result['args']['createdAt']
        }
        if streamData:
            #alerts or db tasks from here
            print("NEW STREAM CREATED", streamData)
        else:
            print("No stream data")
        
    except:
        traceback.print_exc()

async def listen_to_new_testnet_stream_creation(event_filter, poll_interval):
    try:
        while True:
            for LogCreateStream in event_filter.get_new_entries():
                handle_new_stream_creation_event(LogCreateStream)
            await asyncio.sleep(poll_interval)
    except asyncio.CancelledError as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    except asyncio.TimeoutError as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

def handle_contract_events():
    print("Fetching contract event data...")
    kava_evm_testnet_stream_contract = 2221
    new_stream_testnet_event_filter = kava_evm_testnet_stream_contract.events.LogCreateStream.createFilter(fromBlock='latest')
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(
            asyncio.gather(
                listen_to_new_testnet_stream_creation(new_stream_testnet_event_filter, 2),
            )
        )
    except asyncio.TimeoutError:
        print("Timeout error")
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
    finally:
        loop.close()

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'status': 'Active'
    })

@app.route('/api/v1/presale/phase/<int:id>/info', methods=['GET'])
@only_when_authenticated
def get_presale_phase_details(id):
    return presale_service.get_presale_phase_details(phase_id=int(id))

@app.route('/api/v1/presale/stats', methods=['GET'])
@only_when_authenticated
def get_presale_stats():
    return presale_service.get_presale_stats()

@app.route("/api/v1/presale/buyer/<string:address>/position", methods=['GET'])
@only_when_authenticated
def get_buyer_position(address):
    return presale_service.get_buyer_position(address)

@app.route("/api/v1/presale/phases", methods=['GET'])
@only_when_authenticated
def get_presale_phases():
    return presale_service.get_presale_phases()

@app.route("/api/v1/presale/phases/current", methods=['GET'])
@only_when_authenticated
def get_current_presale_phase():
    return presale_service.get_current_presale_phase()

#{{BASE_URL/api/streams?user=<address>&chain_id=<chain_id>}}
@app.route('/api/v1/streams', methods=['GET'])
@only_when_authenticated
def get_user_stream_data():
    chain = request.args.get('chain')
    user = request.args.get('user')
    data = []
    if user and chain is not None:
        chain_id = int(chain)
        try:
            stream_contract = load_stream_contract_by_chain(chain_id)
            if stream_contract is not None:
                total_user_streams = stream_contract.functions.totalStreamsByUser(user).call()
                if total_user_streams and total_user_streams > 0:
                    for index in range(0, int(total_user_streams)):
                        stream_data = stream_contract.functions.userPaymentStreams(user, index).call()
                        if stream_data is not None:
                            streamId = int(stream_data[10])
                            token_address = stream_data[2]

                            total_deposit = stream_contract.functions.getStreamDeposit(int(streamId)).call()
                            total_withdrawn = stream_contract.functions.getWithdrawnAmount(int(streamId)).call()
                            startTime = stream_contract.functions.getStartTime(int(streamId)).call()
                            stopTime = stream_contract.functions.getStopTime(int(streamId)).call()
                            
                            total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(int(streamId)).call()
                            
                            if total_amount_streamed is not None and total_deposit is not None:
                                if total_deposit > 0:
                                    streamed_percentage = (total_amount_streamed / total_deposit) * 100
                                    formated_percentage = format(streamed_percentage, ".2f")
                                else:
                                    formated_percentage = 0

                            streamStatus = stream_data[11]

                            if startTime != 0 and stopTime != 0 and stream_data[11] is not None:
                                status = compare_stream_durations(startTime, stopTime, streamStatus[0])
                            else:
                                status = None
                            #status = stream_contract.functions.getStatus(int(streamId)).call()

                            stream_info = {
                                'streamId': streamId, 
                                'deposit': total_deposit,#stream_data[6],
                                #'ratePerSecond': stream_data[2],
                                #'remainingBalance': remaining_balance,
                                'createdAt': stream_data[3],
                                'startTime': startTime,#stream_data[4],
                                'stopTime': stopTime, #stream_data[5],
                                'recipient': stream_data[1],
                                'sender': stream_data[0],
                                'tokenAddress': token_address,
                                #'isEntity': stream_data[10],
                                #'asset': token_info,
                                'totalAmountWithdrawn': total_withdrawn, #stream_data[7],
                                'protocolFeeAmount': stream_data[9],
                                #'balances': balances,
                                'status': status,
                                'type': stream_types['outgoing'] if stream_data[0] == user else stream_types['incoming'],
                                'percentageStreamed': formated_percentage
                            }

                            data.append(stream_info)
                
                    data.sort(key=lambda x: x['createdAt'], reverse=True)

                    return {
                        'status': True,
                        'status_code': 200,
                        'data': data,
                        'message': 'Success'
                    }
                else:
                    return {
                        'status': True,
                        'status_code': 200,
                        'data': [],
                        'message': 'Success'
                    }
            else:
                return jsonify({
                    'status' : True,
                    'status_code': 200,
                    'data': [],
                    'message': 'No chain specified'
                })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 200,
                'data': [],
                'message': 'Error! Something went wrong'
            }
    else:
        return {
            'status': True,
            'status_code': 200,
            'data': [],
            'message' : 'User address and chain id not specified'
        }

#Get stream info by stream id
#{{BASE_URI}}/api/stream/id/details?user=address
@app.route('/api/v1/stream/<int:id>/details', methods=['GET'])
@only_when_authenticated
def get_stream_by_id(id):
    try:
        chain_id = request.args.get('chain')
        user = request.args.get('user')
        stream_contract = load_stream_contract_by_chain(int(chain_id))

        if stream_contract is not None:
            stream_info = stream_contract.functions.getStream(id).call()
        
            if stream_info is not None:
                streamId = int(stream_info[10])
                sender = stream_info[0]
                recipient = stream_info[1]
                start_time = stream_info[4]
                stop_time = stream_info[5]
                token_address = stream_info[2]
                #total_deposit = stream_info[6]

                token_info = get_er20_contract_from_address(int(chain_id), token_address)
                if token_info is not None:
                    token_info['address'] = token_address
                else:
                    token_info = None

                remaining_balance = stream_contract.functions.getRemainingBalance(streamId).call()
                sender_balance = stream_contract.functions.getSenderBalance(streamId).call()
                recipient_balance = stream_contract.functions.getRecipientBalance(streamId).call()
                total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(streamId).call()
                total_deposit = stream_contract.functions.getStreamDeposit(int(streamId)).call()

                streamStatus = stream_info[11]

                if token_info is not None:
                    token_decimals = token_info.get('decimals', None)
                else:
                    token_decimals = None

                if token_decimals is not None and token_decimals > 0:
                    formated_sender_balance = sender_balance / (10 ** token_decimals)
                    formated_recipient_balance = recipient_balance / (10 ** token_decimals)
                    formated_total_amount_streamed = total_amount_streamed / (10 ** token_decimals)
                    formarted_remaining_balance = remaining_balance / (10 ** token_decimals)
                    formated_total_amount_withdrawn = stream_info[7] / (10 ** token_decimals)

                    formated_deposit_amount = total_deposit / (10 ** token_decimals)

                    formated_protocol_fee_amount =  stream_info[9] / (10 ** token_decimals)
                else:
                    formated_sender_balance = None
                    formated_recipient_balance = None
                    formated_total_amount_streamed = None
                    formarted_remaining_balance = None
                    formated_total_amount_withdrawn = None

                    formated_deposit_amount = None

                    formated_protocol_fee_amount =  None

                balances = {
                    'senderBalance': format(formated_sender_balance, ".8f") if formated_sender_balance is not None else None,
                    'recipientBalance': format(formated_recipient_balance, ".8f") if formated_recipient_balance is not None else None,
                    'totalAmountStreamed': format(formated_total_amount_streamed, ".8f") if formated_total_amount_streamed is not None else None,
                    'remainingBalance': format(formarted_remaining_balance, ".8f") if formarted_remaining_balance is not None else None,
                    'totalAmountWithdrawn': format(formated_total_amount_withdrawn, ".8f") if formated_total_amount_withdrawn is not None else None
                }
                
                if start_time != 0 and stop_time != 0 and streamStatus[0] is not None:
                    status = compare_stream_durations(start_time, stop_time, streamStatus[0])
                else:
                    status = None

                #%streamed = (total streamed/deposited amount* 100)
                if total_deposit > 0:
                    streamed_percentage = format(float((total_amount_streamed /  total_deposit ) * 100), ".2f")
                    remaining_percentage = format(float((remaining_balance / total_deposit) * 100), ".2f") if \
                        remaining_balance is not None else 0
                else:
                    streamed_percentage = 0
                    remaining_percentage = 0
                
                if balances['totalAmountStreamed'] is not None:
                    if float(balances['totalAmountStreamed']) > 0:
                        withdrawn_percentage = format(float((formated_total_amount_withdrawn / float(balances['totalAmountStreamed'])) * 100), ".2f") if \
                            formated_total_amount_withdrawn is not None else None
                    else:
                        withdrawn_percentage = 0
                else:
                    withdrawn_percentage = 0

                #remaining Percentage = total remaining / total deposited * 100

                #rate_per_second = calculate_rate_per_second(total_deposit, start_time, stop_time, token_decimals)

                statistics = {
                    'streamedPercentage': streamed_percentage,
                    'withdrawnPercentage': withdrawn_percentage,
                    'remainingPercentage': remaining_percentage,
                    #'ratePerSecond': rate_per_second
                }

                if sender is not None or sender == ZERO_ADDRESS:
                    type = stream_types['outgoing'] if sender == user else stream_types['incoming']
                else:
                    type = None

                return jsonify({
                    'message': 'Success',
                    'status': True,
                    'status_code': 200,
                    'data': {
                        'streamId': streamId,
                        'sender': sender,
                        'recipient': recipient,
                        'streamId': streamId,
                        'depositedAmount': format(formated_deposit_amount, ".8f") if formated_deposit_amount is not None else None,
                        'tokenAddress': token_address,
                        'startTime': start_time,
                        'stopTime': stop_time,
                        #'remainingBalance': remaining_balance,
                        #'remainingBalance': stream_info[7],
                        
                        'createdAt': stream_info[3],
                        'status': status,
                        'isCancelled': streamStatus[0] if streamStatus[0] is not None else None,
                        'isDepleted': True if total_amount_streamed == total_deposit else False ,
                       # 'isActive': is_active,
                        'type': type,
                        #'canWithDraw': withdrawable,
                        'balances': balances,
                        'asset': token_info,
                        'protocolFeeAmount': format(formated_protocol_fee_amount, ".3f") if formated_protocol_fee_amount is not None else 0,
                        'statistics': statistics
                    }
                })
            else:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'data': [],
                    'message' : 'Success'
                })
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }

#{{BASE_URI}}/api/v1/stream/100/balances?user=0x
@app.route('/api/v1/stream/<int:id>/balances')
@only_when_authenticated
def fetch_user_balances_by_stream(id):
    chain_id = request.args.get('chain')
    user = request.args.get('user')

    try:
        stream_contract = load_stream_contract_by_chain(int(chain_id))
        if stream_contract is not None:
            stream_info = stream_contract.functions.getStream(int(id)).call()
            sender = stream_info[0] 
            recipient = stream_info[1]

            remaining_balance = stream_contract.functions.getRemainingBalance(int(id)).call()
            sender_balance = stream_contract.functions.getSenderBalance(int(id)).call()
            recipient_balance = stream_contract.functions.getRecipientBalance(int(id)).call()
            total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(int(id)).call()

            balances = {
                'senderBalance': sender_balance,
                'recipientBalance': recipient_balance,
                'totalAmountStreamed': total_amount_streamed,
                'remainingBalance': remaining_balance,
                'totalAmountWithdrawn': stream_info[7]
            }

            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data' : {
                    'sender': sender,
                    'recipient': recipient,
                    'balances': balances
                }
            })
        else:
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data' : None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }

#{{BASE_URI}}/api/v1/stream/100/asset?chain=<chain_id>
@app.route('/api/v1/stream/<int:id>/asset')
@only_when_authenticated
def fetch_stream_asset_info(id):
    chain_id = request.args.get('chain')
    user = request.args.get('user')

    try:
        stream_contract = load_stream_contract_by_chain(int(chain_id))
        if stream_contract is not None:
            stream_info = stream_contract.functions.getStream(int(id)).call()
            token_address = stream_info[2]
            token_info = get_er20_contract_from_address(int(chain_id), token_address)

            if token_info is not None:
                token_info['address'] = token_address
            else:
                token_info = None
            
            return jsonify({
                'message': 'Success',
                'status_code': 200,
                'status': True,
                'data': {
                    'asset': token_info
                }
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }

@app.route('/api/v1/stream/<int:id>/remaining_balance', methods=['GET'])
@only_when_authenticated
def get_stream_remaining_balance(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            remaining_balance = stream_contract.functions.getRemainingBalance(int(id)).call()
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': remaining_balance
            })
        else:
            return jsonify({
                'message': 'Chain Id not provided',
                'status': True,
                'sattus_code': 200,
                'data': None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
    }

@app.route('/api/v1/stream/<int:id>/sender_balance', methods=['GET'])
@only_when_authenticated
def get_stream_sender_balance(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            sender_balance = stream_contract.functions.getSenderBalance(int(id)).call()
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': sender_balance
            })
        else:
            return jsonify({
                'message': 'Chain Id not provided',
                'status': True,
                'sattus_code': 200,
                'data': None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
    }

@app.route('/api/v1/stream/<int:id>/recipient_balance', methods=['GET'])
@only_when_authenticated
def get_stream_recipient_balance(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            recipient_balance = stream_contract.functions.getRecipientBalance(int(id)).call()
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': recipient_balance
            })
        else:
            return jsonify({
                'message': 'Chain Id not provided',
                'status': True,
                'sattus_code': 200,
                'data': None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
    }

@app.route('/api/v1/stream/<int:id>/total_streamed', methods=['GET'])
@only_when_authenticated
def get_total_streamed(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(int(id)).call()
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': total_amount_streamed
            })
        else:
            return jsonify({
                'message': 'Chain Id not provided',
                'status': True,
                'sattus_code': 200,
                'data': None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
    }

@app.route('/api/v1/stream/<int:id>/total_deposit', methods=['GET'])
@only_when_authenticated
def get_total_deposit(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_deposit = stream_contract.functions.getStreamDeposit(int(id)).call()
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': total_deposit
            })
        else:
            return jsonify({
                'message': 'Chain Id not provided',
                'status': True,
                'sattus_code': 200,
                'data': None
            })
    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }

@app.route('/api/v1/stream/<int:id>/streamed_percentage', methods=['GET'])
@only_when_authenticated
def get_streamed_percentage(id):
    try:
        chain_id = request.args.get('chain')
        if chain_id is not None:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(int(id)).call()
            total_deposit = stream_contract.functions.getStreamDeposit(int(id)).call()

            if total_amount_streamed is not None and total_deposit is not None:
                if total_deposit > 0:
                    streamed_percentage = (total_amount_streamed / total_deposit) * 100
                    formated_percentage = format(streamed_percentage, ".2f")
                    return jsonify({
                        'message': 'Success',
                        'status': True,
                        'status_code': 200,
                        'data':  formated_percentage
                    })
                else:
                    return jsonify({
                        'message': 'Success',
                        'status': True,
                        'status_code': 200,
                        'data':  None
                    })
            else:
                return {
                    'status': True,
                    'status_code': 200,
                    'data': None,
                    'message': 'No data'
                }

        else:
            return {
                'status': True,
                'status_code': 200,
                'data': None,
                'message': 'Chain not provided'
            }

    except:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }

@app.route('/api/v1/stream/<int:id>/withdrawn_amount', methods=['GET'])
@only_when_authenticated
def get_withdrawn_amount(id):
    chain_id = request.args.get('chain')
    if chain_id:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_withdrawn = stream_contract.functions.getWithdrawnAmount(int(id)).call()
            if total_withdrawn is not None:
                amount = total_withdrawn
            else:
                amount = None
            return jsonify({
                'nessage': 'Success',
                'status': True,
                'status_code': 200,
                'data': amount
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
    })

@app.route('/api/v1/stream/<int:id>/protocol_fees', methods=['GET'])
@only_when_authenticated
def get_protocol_fees_per_stream(id):
    chain_id = request.args.get('chain')
    if chain_id:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_fees_paid = stream_contract.functions.getProtocolFees(int(id)).call()
            if total_fees_paid is not None:
                amount = total_fees_paid
            else:
                amount = None
            return jsonify({
                'nessage': 'Success',
                'status': True,
                'status_code': 200,
                'data': amount
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        })    
    
@app.route('/api/v1/asset/total_liquidity', methods=['GET'])
@only_when_authenticated
def get_total_liquidity_per_asset():
    chain_id = request.args.get('chain')
    asset_address = request.args.get('asset')
    if chain_id:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_liquidity = stream_contract.functions.totalLiquidityPerAsset(asset_address).call()
            if total_liquidity is not None:
                amount = total_liquidity
            else:
                amount = None
            return jsonify({
                'nessage': 'Success',
                'status': True,
                'status_code': 200,
                'data': amount
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        })

@app.route('/api/v1/asset/total_fees', methods=['GET'])
@only_when_authenticated
def get_protocol_fees_per_asset():
    chain_id = request.args.get('chain')
    asset_address = request.args.get('asset')
    if chain_id:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_protocol_fees = stream_contract.functions.totalProtocolFeesByAsset(asset_address).call()
            if total_protocol_fees is not None:
                amount = total_protocol_fees
            else:
                amount = None
            return jsonify({
                'nessage': 'Success',
                'status': True,
                'status_code': 200,
                'data': amount
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        })      

@app.route('/api/v1/stream/<int:id>/rate_per_second', methods=['GET'])
@only_when_authenticated
def get_stream_rate_per_second(id):
    chain_id = request.args.get('chain')

    if chain_id:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            rate_per_second = stream_contract.functions.getRatePerSecond(int(id)).call()
            if rate_per_second is not None:
                amount = rate_per_second
            else:
                amount = None
            return jsonify({
                'nessage': 'Success',
                'status': True,
                'status_code': 200,
                'data': amount
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        }) 
    
@app.route('/api/v1/fees/<user>/total_fees_per_asset', methods=['GET'])
@only_when_authenticated
def get_user_fee_portfolio_per_asset(user):
    chain_id = request.args.get('chain')
    fee_data = []
    
    assets = []

    if chain_id and user:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_active_assets = stream_contract.functions.totalActiveAssets().call()

            if total_active_assets and total_active_assets > 0:
                for index in range(0, int(total_active_assets)):
                    active_asset_addresses = stream_contract.functions.activeAssets(index).call()
                    assets.append(active_asset_addresses)

                for k in assets:
                    total_fees_by_asset = stream_contract.functions.totalFeesByUserPerAsset(user, k).call()
                    asset_info = get_er20_contract_from_address(chain=int(chain_id), token_address=k)
                    decimals = asset_info.get('decimals', None)
                    fee_amount_formated = total_fees_by_asset / (10 ** decimals)

                    fee_data.append({
                        'user_address': user,
                        'asset_address': k,
                        'asset_name': asset_info.get('name', None),
                        'asset_symbol': asset_info.get('symbol', None),
                        'total_fees': format(fee_amount_formated, ".3f") if fee_amount_formated else 0
                    })

                return jsonify({
                    'nessage': 'Success',
                    'status': True,
                    'status_code': 200,
                    'data': fee_data
                })

        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        }) 

@app.route('/api/v1/streams/<user>/total_streams_by_category', methods=['GET'])
@only_when_authenticated
def het_total_user_streams_by_category(user):
    chain_id = request.args.get('chain')
    data = []
    result = {}
    
    if chain_id and user:
        try:
            total_incoming_streams = 0
            total_outgoing_streams = 0

            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_user_streams = stream_contract.functions.totalStreamsByUser(user).call()
            for index in range(0, int(total_user_streams)):

                stream_data = stream_contract.functions.userPaymentStreams(user, index).call()
                if stream_data is not None:
                    stream_info = {
                       'createdAt': stream_data[3],
                        'type': stream_types['outgoing'] if stream_data[0] == user else stream_types['incoming']
                    }

                    data.append(stream_info)
                
            data.sort(key=lambda x: x['createdAt'], reverse=True)

            incoming_streams = [i for i in data if i['type'] == 'Incoming']

            outgoing_streams = [i for i in data if i['type'] == 'Outgoing']

            total_incoming_streams += len(incoming_streams)
            total_outgoing_streams += len(outgoing_streams)

            result.update({
                'user_address': user,
                'chain_id': chain_id,
                'totalStreams':  total_user_streams,
                'totalIncomingStreams': total_incoming_streams,
                'totalOutgoingStreams': total_outgoing_streams
            })

            return jsonify({
                'message': 'Success',
                'status': True,
                'status_code': 200,
                'data': result
            })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        }) 


@app.route('/api/v1/liquidity/<user>/total_liquidity_per_asset', methods=['GET'])
@only_when_authenticated
def get_user_liquidity_portfolio_per_asset(user):
    chain_id = request.args.get('chain')
    fee_data = []
    
    assets = []

    if chain_id and user:
        try:
            stream_contract = load_stream_contract_by_chain(int(chain_id))
            total_active_assets = stream_contract.functions.totalActiveAssets().call()

            if total_active_assets and total_active_assets > 0:
                for index in range(0, int(total_active_assets)):
                    active_asset_addresses = stream_contract.functions.activeAssets(index).call()
                    assets.append(active_asset_addresses)

                for k in assets:
                    total_user_liquidity_by_asset = stream_contract.functions.totalDepositByUserPerAsset(user, k).call()
                    asset_info = get_er20_contract_from_address(chain=int(chain_id), token_address=k)
                    decimals = asset_info.get('decimals', None)
                    liquidity_amount_formated = total_user_liquidity_by_asset / (10 ** decimals)

                    fee_data.append({
                        'user_address': user,
                        'asset_address': k,
                        'asset_name': asset_info.get('name', None),
                        'asset_symbol': asset_info.get('symbol', None),
                        'total_available_liquidity': format(liquidity_amount_formated, ".3f") if liquidity_amount_formated else 0
                    })

                return jsonify({
                    'nessage': 'Success',
                    'status': True,
                    'status_code': 200,
                    'data': fee_data
                })

        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
        })
    
@app.route('/api/v1/token_lockups/list', methods=['GET'])
@only_when_authenticated
def get_token_lockups_by_user():
    chain_id = request.args.get('chain')
    user = request.args.get('user')
    data = []

    if chain_id and user:
        try:
            token_lockup_contract = load_token_lock_contract_by_chain(chain_id=int(chain_id))
            if token_lockup_contract is not None:
                total_lockups_by_ser = token_lockup_contract.functions.totalLockupsByUser(user).call()
                if total_lockups_by_ser and total_lockups_by_ser > 0:
                    for index in range(0, int(total_lockups_by_ser)):
                        user_lockups = token_lockup_contract.functions.userLockuData(user, index).call()
                        if user_lockups is not None:
                            user_lockup_data = {
                                'lockup_id' : user_lockups[0],
                                'asset' : user_lockups[1],
                                'owner' : user_lockups[2],
                                'recipient' : user_lockups[3],
                                'title' : user_lockups[4],
                                'deposit' : user_lockups[5],
                                'unlock_date' : user_lockups[6],
                                'createdAt' : user_lockups[10],
                                'type': "Incoming" if user_lockups[2] != user else "Outgoing"
                            }

                            data.append(user_lockup_data)
                           
                        
                    data.sort(key=lambda x: x['createdAt'], reverse=True)

                    return {
                        'status': True,
                        'status_code': 200,
                        'data': data,
                        'message': 'Success'
                    }
                else:
                    return {
                        'status': True,
                        'status_code': 200,
                        'data': [],
                        'message': 'Empty dataset'
                    }
            else:
                return jsonify({
                    'status' : False,
                    'status_code': 500,
                    'data': None,
                    'message': 'Error! Something went wrong'
                })
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return {
                'status': False,
                'status_code': 500,
                'data': None,
                'message': 'Error! Something went wrong'
            }
    else:
        return jsonify({
            'message': 'Success',
            'status': True,
            'status_code': 200,
            'data': None
    })

@app.route('/api/v1/token_lockups/<int:id>/details', methods=['GET'])
@only_when_authenticated
def get_lockup_by_id(id):
    try:
        chain_id = request.args.get('chain')
        user = request.args.get('user')

        lockup_item_info = {}
        
        locked_supply_percentage = None
        withdrawn_percentage = None
        lockup_type = None

        if chain_id and user:
            token_lock_contract = load_token_lock_contract_by_chain(chain_id=int(chain_id))
            if token_lock_contract is not None:
                lockup_item = token_lock_contract.functions.getLockupInfo(int(id)).call()
                if lockup_item is not None:
                    _asset_info = get_er20_contract_from_address(chain=int(chain_id), token_address=lockup_item[3])
                    if _asset_info is not None:
                        _asset_info['address'] =  lockup_item[3]

                    token_decimals = _asset_info.get('decimals')
                    deposit = lockup_item[2]
                    withdrawn = lockup_item[6]

                    formated_deposit = deposit / (10 ** int(token_decimals))
                    formated_balance = lockup_item[5] / (10 ** int(token_decimals))
                    formated_total_withdrawn = withdrawn / (10 ** int(token_decimals))

                    
                    total_supply = _asset_info.get("total_supply")
                    if total_supply is not None and total_supply > 0 and token_decimals is not None and token_decimals > 0:
                        locked_supply_percentage = ((lockup_item[2] / total_supply) * 100) / (10 ** token_decimals)

                    if deposit is not None and deposit > 0 and token_decimals is not None and token_decimals > 0:
                        withdrawn_percentage = ((withdrawn / deposit) * 100) / (10 ** token_decimals)

                    unlockDateTs = lockup_item[7] 
                    creationDateTs = lockup_item[9]

                    total_lockup_duration_in_sec = get_total_seconds_from_timestamps(start_timestamp=creationDateTs, end_timestamp=unlockDateTs)

                    duration = format_lockup_duration(seconds=total_lockup_duration_in_sec)

                    lockup_owner = lockup_item[0]
                    lockup_recipient = lockup_item[1]

                    if lockup_owner == lockup_recipient or lockup_owner == user:
                        lockup_type = "Outgoing"
                    else:
                        lockup_type = "Incoming"

                    lockup_item_info.update({
                        'lockupId': id,
                        'owner': lockup_owner,
                        'recipient': lockup_recipient,
                        'deposit' : format(formated_deposit, '.3f'), 
                        'asset' : _asset_info,
                        'title' : lockup_item[4],
                        'remainingBalance' : format(formated_balance, ".3f"), 
                        'totalWithdrawn' : format(formated_total_withdrawn, '.3f'), 
                        'unlockDate' : unlockDateTs,
                        'lockDuration': duration,
                        'lastUnlockDate' : lockup_item[8],
                        'percentageOfSupplyLocked': format(locked_supply_percentage, '.4f'),
                        'percentageOfLockupWithdrawn': format(withdrawn_percentage, '.2f'),
                        'createdAt': creationDateTs,
                        'type': lockup_type
                    })

                    return jsonify({
                        'status': True,
                        'status_code' : 200,
                        'data': lockup_item_info,
                        'message': 'Success'
                    })
                else:
                    return jsonify({
                        'status': False,
                        'status_code': 404,
                        'data': [],
                        'message' : 'Lockup Item Not Found'
                })
            else:
                return jsonify({
                    'status' : False,
                    'status_code': 500,
                    'data': None,
                    'message': 'Error! Something went wrong communicating with contract'
                    })
        else:
            return jsonify({
                'status':  False,
                'status_code': 500,
                'data': None,
                'message': "Wrong user and chain parameters"
            })

    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }
    

@app.route('/api/v1/streams/incoming', methods=['GET'])
@only_when_authenticated
def get_incoming_streams_from_v2():
    recipient = request.args.get('recipient')
    chain_id = request.args.get('chain')
    stream_info = None
    endpoint = graphql_service.get_endpoint_by_chain(chain_id=int(chain_id))

    is_cancelled = False

    response_data = []

    variables = {
        'recipient': recipient
    }

    query = """
        query getIncomingUserStreams($recipient: String!)
        {
            streams(first: 1000, orderBy: timestamp, orderDirection: desc, where:{recipient: $recipient}){
                id
                deposit
                startTime
                stopTime
                recipient
                sender
                timestamp
                token {
                    id
                    decimals
                    symbol
                    name
                }
                cancellation{
                    id
                    recipientBalance
                    senderBalance
                    timestamp
                    txhash
                }
            }
        }"""
    try:
        if int(chain_id) not in AjiraPayStreamConsts.ACTIVELY_SUPPORTED_CHAINS:
            return jsonify({
                'status': True,
                'status_code': 200,
                'data': [],
                'message': 'Chain not supported'
            })
        if endpoint is not None:
            res = requests.post(endpoint, json={'query': query, 'variables': variables})
            data = res.json()  
            data = data['data']['streams']
            data = filter(lambda x: x['cancellation'] is None, data)

            stream_contract = web3_service.get_v2_stream_contract_by_chain(chain_id=int(chain_id))
           
            for i in data:
                stream_id = i['id']

                try:
                    stream_info = stream_contract.functions.getStream(int(stream_id)).call()
                except ContractLogicError as e: 
                    continue

                token_address = stream_info[3]
                recipient = stream_info[1]
                sender = stream_info[0]
                deposit = stream_info[2]
                remaining_balance  = stream_info[6]
                rate_per_second = stream_info[7]

                recipient_balance = stream_contract.functions.balanceOf(int(stream_id), recipient).call()
                sender_balance = stream_contract.functions.balanceOf(int(stream_id), sender).call()

                total_withdrawn = deposit - remaining_balance

                total_amount_by_recipient = recipient_balance + total_withdrawn

                streamed_percentage = calculate_percentage_streamed(deposit=deposit, recipient_balance=total_amount_by_recipient)

                token_info = get_er20_contract_from_address(int(chain_id), token_address)

                token_decimals = token_info.get('decimals')

                if i['cancellation'] is not None:
                    is_cancelled = True
                
                status = compare_stream_durations(start_time=i['startTime'], stop_time=i['stopTime'], is_cancelled=is_cancelled)

                response_data.append({
                    'id': stream_id,
                    'startTime': i['startTime'],
                    'stopTime': i['stopTime'],
                    'timestamp': i['timestamp'],
                    'deposit': i['deposit'],
                    'tokenAddress': token_address,
                    'tokenSymbol': token_info.get('symbol'),
                    'decimals': token_decimals,
                    'recipient': i['recipient'],
                    'sender': i['sender'],
                    'recipientBalance': recipient_balance,
                    'senderBalance': sender_balance,
                    'ratePerSecond': rate_per_second,
                    'streamedPercentage': format(streamed_percentage, '.2f'),
                    'chainId': int(chain_id),
                    'status': status
                })
            
            return jsonify({
                'message': 'Success',
                'status': True,
                'status_code': 200,
                'data': response_data
            })
        else:
            return {
                'status': False,
                'status_code': 500,
                'data': [],
                'message': 'Something went wrong fetching stream data'
        }
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        logger.info(f"Something went wrong {e}")
        return {
            'status': False,
            'status_code': 500,
            'data': [],
            'message': 'Error! Something went wrong'
        }
    
@app.route('/api/v1/streams/outgoing', methods=['GET'])
@only_when_authenticated
def get_outgoing_streams_from_v2():
    sender = request.args.get('sender')
    chain_id = request.args.get('chain')
    response_data = []
    
    endpoint = graphql_service.get_endpoint_by_chain(chain_id=int(chain_id))

    is_cancelled = False
    stream_info = None

    variables = {
        'sender': sender
    }

    query = """
        query getOutgoingUserStreams($sender: String!)
        {
            streams(first: 1000, orderBy: timestamp, orderDirection: desc, where:{sender: $sender}){
                id
                deposit
                startTime
                stopTime
                recipient
                sender
                timestamp
                token {
                    id
                    decimals
                    symbol
                    name
                }
                cancellation{
                    id
                    recipientBalance
                    senderBalance
                    timestamp
                    txhash
                }
            }
        }"""
    try:
        if int(chain_id) not in AjiraPayStreamConsts.ACTIVELY_SUPPORTED_CHAINS:
            return jsonify({
                'status': True,
                'status_code': 200,
                'data': [],
                'message': 'Chain not supported'
            })
        if endpoint is not None:
            res = requests.post(endpoint, json={'query': query, 'variables': variables})
            data = res.json()  
            data = data['data']['streams']
            data = filter(lambda x: x['cancellation'] is None, data)

            for i in data:
                stream_id = i['id']

                stream_contract = web3_service.get_v2_stream_contract_by_chain(chain_id=int(chain_id))
                try:
                    stream_info = stream_contract.functions.getStream(int(stream_id)).call()
                except ContractLogicError as e: 
                    continue
                
                stream_creator = stream_info[0]
                token_address = stream_info[3]
                recipient = stream_info[1]
                deposit = stream_info[2]
                remaining_balance  = stream_info[6]
                rate_per_second = stream_info[7]

                recipient_balance = stream_contract.functions.balanceOf(int(stream_id), recipient).call()
                sender_balance = stream_contract.functions.balanceOf(int(stream_id), stream_creator).call()

                total_withdrawn = deposit - remaining_balance

                total_amount_by_recipient = recipient_balance + total_withdrawn

                streamed_percentage = calculate_percentage_streamed(deposit=deposit, recipient_balance=total_amount_by_recipient)
                
                token_info = get_er20_contract_from_address(int(chain_id), token_address)

                token_decimals = token_info.get('decimals')

                if i['cancellation'] is not None:
                    is_cancelled = True
                
                status = compare_stream_durations(start_time=i['startTime'], stop_time=i['stopTime'], is_cancelled=is_cancelled)

                response_data.append({
                    'id': stream_id,
                    'startTime': i['startTime'],
                    'stopTime': i['stopTime'],
                    'timestamp': i['timestamp'],
                    'deposit': i['deposit'],
                    'tokenAddress': token_address,
                    'tokenSymbol': token_info.get('symbol'),
                    'decimals': token_decimals,
                    'recipient': i['recipient'],
                    'sender': i['sender'],
                    'recipientBalance': recipient_balance,
                    'senderBalance': sender_balance,
                    'ratePerSecond': rate_per_second,
                    'streamedPercentage': format(streamed_percentage, '.2f'),
                    'chainId': int(chain_id),
                    'status': status
                })
            
            return jsonify({
                'message': 'Success',
                'status': True,
                'status_code': 200,
                'data': response_data
            })
        else:
            return {
                'status': False,
                'status_code': 500,
                'data': [],
                'message': 'Invalid endpoint'
        }
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        logger.info(f"Something went wrong {e}")
        return {
            'status': False,
            'status_code': 500,
            'data': [],
            'message': 'Error! Something went wrong'
        }

@app.route('/api/v2/leaderboard', methods=['GET'])
@only_when_authenticated
def fetch_leaderboard():
    chain_id = request.agrs.get('chain')
    endpoint = graphql_service.get_endpoint_by_chain(chain_id=int(chain_id))

    query = """
        query FetchStreamsOnLeaderBoard(){
            streams(first: 1000, orderBy: timestamp, orderDirection: desc, where:{cancelation: null}){
                
            }
        }
    """
    
@app.route('/api/v1/asset_price', methods=['GET'])
def fetch_asset_price():
    base_asset = request.args.get('base_asset')
    chain_id = request.args.get('chain')
    try:
        if int(chain_id) not in AjiraPayStreamConsts.SUPPORTED_PRICE_FEED_CHAINS:
            return jsonify({
                'status': False,
                'status_code': 400,
                'data': None,
                'message': 'Chain not supported'
            })
        
        if base_asset not in AjiraPayStreamConsts.SUPPORTED_ORACLE_ASSETS:
            return jsonify({
                'status': False,
                'status_code': 400,
                'data': None,
                'message': 'Asset not supported'
            })
        
        contract = web3_service.get_oracle_contract_by_chain_and_base_asset(chain_id=int(chain_id), base_asset=base_asset)
        oracle_price = contract.functions.latestRoundData().call()
        decimals = contract.functions.decimals().call()
        price = format(oracle_price[1] / (10 ** decimals), '.2f')
        # uint80 roundId,
        # int256 answer,
        # uint256 startedAt,
        # uint256 updatedAt,
        # uint80 answeredInRound
        return jsonify({
            'message': 'Success',
            'status_code': 200,
            'status': True,
            'data': price
        })

    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return {
            'status': False,
            'status_code': 500,
            'data': None,
            'message': 'Error! Something went wrong'
        }
    
@app.route('/api/wallet/ethereum/generate', methods=['GET'])
def generate_new_ethereum_wallet():
    address, private_key = wallet_service.generate_ethereum_wallet()
    return jsonify({
        'status': True,
        'message': 'Success',
        'status_code': 200,
        'data': {
            'address': address,
            'private_key': private_key,
            'address_type': "ethereum"
        }
    })

@app.route('/api/wallet/bitcoin/generate', methods=['GET'])
def generate_new_bitcoin_wallet():
    wallet_name = request.args.get('name')
    if wallet_name is not None:
        try:
            if(wallet_exists(wallet_name)):
                return jsonify({
                    'message': 'Wallet exists',
                    'data': None,
                    'status': False,
                    'status_code': 400
                })
            
            address, private_key = wallet_service.generate_bitcoin_wallet(wallet_name)

            return jsonify({
                'status': True,
                'message': 'success',
                'status_code': 200,
                'data': {
                    'address': address,
                    'private_key': private_key,
                    'address_type': "bitcoin"
                }
        })
        except:
            return jsonify({
                'status': False,
                'message': 'Error, wallet not generated',
                'status_code': 500,
                'data': None
            })
    else:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': "Error, wallet name not provided",
            'status_code': 400,
            'data': None
    })

@app.route('/api/v1/wallet/asset_balance', methods=['GET'])
def get_crypto_asset_balance():
    asset_address = request.args.get('asset_address')
    user_address = request.args.get('user_address')
    chain_id = request.args.get('chain')
    formated_balance = 0

    try:
        if int(chain_id) not in AjiraPayStreamConsts.SUPPORTED_PRICE_FEED_CHAINS:
            return jsonify({
                'status': False,
                'status_code': 400,
                'data': None,
                'message': 'Chain not supported'
            })
            
        if asset_address not in AjiraPayStreamConsts.SUPPORTED_ON_OFF_ASSETS_BY_ADDRESS:
            return jsonify({
                'status': False,
                'status_code': 400,
                'data': None,
                'message': 'Asset not supported'
            })
        
        if user_address is None:
            return jsonify({
                'status': False,
                'status_code': 400,
                'data': None,
                'message': 'User address not specified'
            })
        
        escrow_contract = web3_service.get_payment_escrow_contract_by_chain(chain_id=int(chain_id))
        if escrow_contract is None:
            return jsonify({
                'status': False,
                'message': "Error, could not fetch contrat",
                'status_code': 400,
                'data': 0    
            })

        user_balance = escrow_contract.functions.getUserCUSDBalance(
            Web3.to_checksum_address(user_address)
        ).call()

        if user_balance is not None:
            formated_balance = user_balance / (10 ** AjiraPayStreamConsts.cUSD_TOKEN_DECIMALS)
            
        else:
            return jsonify({
                'status': False,
                'message': "Error, could not fetch asset balance",
                'status_code': 400,
                'data': 0   
        })
        return jsonify({
            'status': True,
            'message': "Success",
            'status_code': 200,
            'data': format(formated_balance, ".4f")
        })

    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': "Error, something went wrong fetching user asset balance",
            'status_code': 500,
            'data': None
    })

@app.route('/api/v1/payments/execute', methods=['POST'])
def execute_asset_purchase():
    try:
        if request.method == "POST":
            request_data = request.get_json();

            chain_id = request_data['chain']
            recipient_address = request_data['recipient_address']
            asset_address = request_data['asset_address']
            amount = request_data['amount']

            if chain_id is None:
                return jsonify({
                    'status': False,
                    'message': "Error, Chain ID not provided",
                    'status_code': 400,
                    'data': None
                })
            if recipient_address is None:
                return jsonify({
                    'status': False,
                    'message': "Error, recipient address not provided",
                    'status_code': 400,
                    'data': None
                })

            if asset_address is None:
                return jsonify({
                    'status': False,
                    'message': "Error, asset address not provided",
                    'status_code': 400,
                    'data': None
                })
            
            if amount is None:
                return jsonify({
                    'status': False,
                    'message': "Error, amount is not provided",
                    'status_code': 400,
                    'data': None
                })
            
            return web3_service.execute_asset_purchase(chain_id, asset_address, recipient_address, amount)
        
        else:
            return jsonify({
                'status': False,
                'message': "Error, method not allowed",
                'status_code': 400,
                'data': None
            })
        
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': "Error, something went wrong executing purchase",
            'status_code': 500,
            'data': None
    })

@app.route('/api/v1/mpesa/access_token', methods=['POST'])
def get_access_token():
    try:
        if request.method == 'POST':
            request_data = request.get_json();
            consumer_key = request_data['consumer_key']
            consumer_secret = request_data['consumer_secret']

            if consumer_key is None:
                return jsonify({
                    'status': False,
                    'message': 'Error: Missing consumer key',
                    'status_code': 400,
                    'data': None
                })
            
            if consumer_secret is None:
                return jsonify({
                    'status': False,
                    'message': 'Error: Missing consumer secret',
                    'status_code': 400,
                    'data': None
                }) 
            
            return mpesa_service.get_access_token(consumer_key, consumer_secret)
        else:
            return jsonify({
                'status': False,
                'message': 'Error: Method not allowed',
                'status_code': 400,
                'data': None
            }) 
            
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': 'Error: Something went wrong',
            'status_code': 500,
            'data': None
        })  

@app.route('/api/v1/mpesa/stkpush', methods=['POST'])
def initiate_mpesa_stkupush_deposit():
    try:
        call_back_url_local = 'https://stream-api-service.ajirapay.finance/api/v1/payments/stk/callback'
        request_data = request.get_json()
        call_back_url = request_data['call_back_url']
        amount = request_data['amount']
        partyA = request_data['partyA']
        
        return mpesa_service.initiate_stk_push(amount,call_back_url,partyA)
    
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': 'Error: Something went wrong initiating mpesa deposit',
            'status_code': 500,
            'data': None
        }) 

@app.route('/api/v1/mpesa/query-stk-push', methods=['POST'])
def query_mpesa_stk_push_transaction():
    try:
        request_data = request.get_json()

        timestamp = request_data['timestamp']
        checkout_request_id = request_data['checkout_request_id']
        password = request_data['password']
        
        return mpesa_service.process_stk_query(password, timestamp, checkout_request_id)
    
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': 'Error: Something went wrong processing stk query',
            'status_code': 500,
            'data': None
        }) 
    
@app.route('/api/v1/payments/stk/callback', methods=['POST'])
def listen_to_stk_callback():
        stk_callback_response = request.get_json()
        log_file = "Mpesastkresponse.json"
        with open(log_file, "a") as log:
            json.dump(stk_callback_response, log)
        
        merchant_request_id = stk_callback_response['Body']['stkCallback']['MerchantRequestID']
        checkout_request_id = stk_callback_response['Body']['stkCallback']['CheckoutRequestID']
        result_code = stk_callback_response['Body']['stkCallback']['ResultCode']
        result_desc = stk_callback_response['Body']['stkCallback']['ResultDesc']
        amount = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][0]['Value']
        transaction_id = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][1]['Value']
        transaction_date = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][3]['Value']
        user_phone_number = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][4]['Value']
    
        headers = {"Accept": "application/json", 'Content-Type': 'application/json'}
        endpoint = "https://api.ajirapay.finance/api/v1/payments/deposits/stk-callback-api"

        data = {
                'data': {
                    'MerchantRequestID': merchant_request_id,
                    'CheckoutRequestID': checkout_request_id,
                    'ResultCode': result_code,
                    'ResultDesc': result_desc,
                    'Amount': amount,
                    'MpesaReceiptNumber': transaction_id,
                    'TransactionDate': transaction_date,
                    'PhoneNumber': user_phone_number
                }
            }
        
        response = requests.post(endpoint, json=data, headers=headers)

        print(response.text)

        response_data = json.loads(response.text)

        if response.status_code == 200:
            return jsonify({
                'status': True,
                'message': 'STK Push callback data posted successfully',
                'status_code': 200,
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc,
                    'initiator_phone': user_phone_number,
                    'amount': amount
                }
            })
        
        else:
            return jsonify({
                'status': False,
                'message': 'Failed to post STK Push callback data',
                'status_code': 500,
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc,
                    'initiator_phone': user_phone_number,
                    'amount': amount
                }
        })

@app.route('/api/v1/payments/b2c/withdrawal/execute', methods=['POST']) 
def process_b2c_payment():
    try:
        payload = request.get_json()
        security_credential = payload['security_credential']
        recipient_phone = payload['recipient_phone']
        amount = payload['amount']
        originator_conversation_id = payload['originator_conversation_id']
        command_id = payload['command_id']
        remarks = payload['remarks']
        occasion = payload['occasion']

        mpesa_b2c_callback_url = 'https://stream-api-service.ajirapay.finance/api/v1/payments/b2c/withdrawal/callback'
        #queue_timeout_url = payload['queue_timeout_url']
        backend_b2c_timeout_listener_endpoint = "https://stream-api-service.ajirapay.finance/api/v1/payments/b2c/withdrawal/timeout"

        if amount == 0:
            return jsonify({
                'status': False,
                'status_code': 400,
                'message': 'Cannot process zero amount on payment',
                'data': None
            })
                    
        if command_id not in AjiraPayStreamConsts.MPESA_ALLOWED_B2C_COMMAND_ID_TYPES:
            return jsonify({
                'status': False,
                'status_code': 400,
                'message': 'Invalid M-Pesa payment type',
                'data': None
            })
        
        return mpesa_service.process_b2c_account_withdrawal(
            security_credential, 
            recipient_phone, 
            amount, 
            originator_conversation_id, 
            mpesa_b2c_callback_url, 
            backend_b2c_timeout_listener_endpoint,
            command_id,
            remarks,
            occasion
        )
        
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'status_code': 500,
            'message': "Failed to process withdrawal",
            'data': {
                'recipient_phone': recipient_phone,
                'amount': amount
            }
        })

@app.route('/api/v1/payments/b2c/withdrawal/callback', methods=['POST'])
def listen_to_b2c_payment_callback():
    try:
        callback_data = request.get_json()

        print(callback_data)

        log_file = "Mpesa_B2C_withdrawal_Response.json"
        with open(log_file, "a") as log:
            json.dump(callback_data, log)

        result_type = callback_data['Result']['ResultType']
        result_code = callback_data['Result']['ResultCode']
        result_desc = callback_data['Result']['ResultDesc']
        originator_conversation_id = callback_data['Result']['OriginatorConversationID']
        mpesa_conversation_id = callback_data['Result']['ConversationID']
        transaction_id = callback_data['Result']['TransactionID']
        #'ResultCode': 2040
        backend_callback_listener_endpoint = "https://api.ajirapay.finance/api/v1/payments/withdrawals/callback"
        headers = {"Accept": "application/json", 'Content-Type': 'application/json'}
        payload = None

        if result_code == 0:
            result_params = callback_data['Result']['ResultParameters']['ResultParameter']
            amount = result_params[0]['Value']
            mpesa_receipt = result_params[1]['Value']
            transaction_completion_datetime = result_params[5]['Value']

            payload = {
                'data': {
                    'ResultType': result_type,
                    'ResultCode': result_code,
                    'ResultDesc': result_desc,
                    'OriginatorConversationID': originator_conversation_id,
                    'ConversationID': mpesa_conversation_id,
                    'TransactionID': transaction_id,
                    'Amount': amount,
                    'TransactionReceipt': mpesa_receipt,
                    'TransactionCompletionDateTime': transaction_completion_datetime,
                    'IsPaymentSuccess': True
                }
            }
        else:
            payload = {
                'data': {
                    'ResultType': result_type,
                    'ResultCode': result_code,
                    'ResultDesc': result_desc,
                    'OriginatorConversationID': originator_conversation_id,
                    'ConversationID': mpesa_conversation_id,
                    'TransactionID': transaction_id,
                    'Amount': None,
                    'TransactionReceipt': transaction_id,
                    'TransactionCompletionDateTime': None,
                    'IsPaymentSuccess': False
                } 
            }

        response = requests.post(backend_callback_listener_endpoint, json=payload, headers=headers)
        #response.raise_for_status()
        #print(response.text)
        # if response.status_code != 200:
        #     return response.json()

        response_data = json.loads(response.text)
        
        print(response_data)

        if response.status_code == 200:
            logger_service.send_payments_error_message_to_slack('@everyone '+ 'M-Pesa B2C Callback data posted sucessully')
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'M-Pesa B2C Callback data posted sucessully',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
                }
            })

        else:
            logger_service.send_payments_error_message_to_slack('@everyone '+ 'Failed to post M-Pesa B2C callback data')
            return jsonify({
                'status': False,
                'status_code': 500,
                'message': 'Failed to post M-Pesa B2C callback data',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
            }
        })
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
                'status': False,
                'status_code': 500,
                'message': 'Failed to post M-Pesa B2C callback data',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
            }
        })

@app.route('/api/v1/payments/b2c/withdrawal/timeout', methods=['POST'])
def listen_to_b2c_payment_queue_timeout():
    try:
        callback_data = request.get_json()
        
        print(callback_data)

        log_file = "Mpesa_B2C_Timeount_Response.json"
        with open(log_file, "a") as log:
            json.dump(callback_data, log)

        message = 'Timeout data %s', callback_data
        logger_service.send_payments_error_message_to_slack('@everyone '+ message)

        return jsonify({
            'status': True,
            'status_code': 200,
            'message': 'Timeout data received successfully',
            'data': ''
        })
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'status_code': 500,
            'message': 'M-Pesa B2C Payment Timeout data received but an error occured processing',
            'data': ''
        })

@app.route('/api/v1/payments/b2c/payments/process', methods=['POST']) 
def process_b2c_send_money():
    try:
        payload = request.get_json()
        security_credential = payload['security_credential']
        recipient_phone = payload['recipient_phone']
        amount = payload['amount']
        originator_conversation_id = payload['originator_conversation_id']
        command_id = payload['command_id']
        remarks = payload['remarks']
        occasion = payload['occasion']

        mpesa_b2c_callback_url = 'https://stream-api-service.ajirapay.finance/api/v1/payments/b2c/payments/callback'
        #queue_timeout_url = payload['queue_timeout_url']
        backend_b2c_timeout_listener_endpoint = "https://stream-api-service.ajirapay.finance/api/v1/payments/b2c/payments/timeout"

        if amount == 0:
            return jsonify({
                'status': False,
                'status_code': 400,
                'message': 'Cannot process zero amount on payment',
                'data': None
            })
                    
        if command_id not in AjiraPayStreamConsts.MPESA_ALLOWED_B2C_COMMAND_ID_TYPES:
            return jsonify({
                'status': False,
                'status_code': 400,
                'message': 'Invalid M-Pesa payment type',
                'data': None
            })
        
        test_amount = "10"

        return mpesa_service.process_b2c_send_money_payment(
            security_credential, 
            recipient_phone, 
            test_amount, #amount, 
            originator_conversation_id, 
            mpesa_b2c_callback_url, 
            backend_b2c_timeout_listener_endpoint,
            command_id,
            remarks,
            occasion
        )
        
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'status_code': 500,
            'message': "Failed to process send money",
            'data': {
                'recipient_phone': recipient_phone,
                'amount': amount
            }
        })

@app.route('/api/v1/payments/b2c/payments/callback', methods=['POST'])
def listen_to_b2c_send_money_payment_callback():
    try:
        callback_data = request.get_json()

        print(callback_data)

        log_file = "Mpesa_B2C_Payments_Send_Money_Response.json"
        with open(log_file, "a") as log:
            json.dump(callback_data, log)

        result_type = callback_data['Result']['ResultType']
        result_code = callback_data['Result']['ResultCode']
        result_desc = callback_data['Result']['ResultDesc']
        originator_conversation_id = callback_data['Result']['OriginatorConversationID']
        mpesa_conversation_id = callback_data['Result']['ConversationID']
        transaction_id = callback_data['Result']['TransactionID']
        #'ResultCode': 2040
        backend_callback_listener_endpoint = "https://api.ajirapay.finance/api/v1/payments/send-money/callback"
        headers = {"Accept": "application/json", 'Content-Type': 'application/json'}
        payload = None

        if result_code == 0:
            result_params = callback_data['Result']['ResultParameters']['ResultParameter']
            amount = result_params[0]['Value']
            mpesa_receipt = result_params[1]['Value']
            transaction_completion_datetime = result_params[5]['Value']

            payload = {
                'data': {
                    'ResultType': result_type,
                    'ResultCode': result_code,
                    'ResultDesc': result_desc,
                    'OriginatorConversationID': originator_conversation_id,
                    'ConversationID': mpesa_conversation_id,
                    'TransactionID': transaction_id,
                    'Amount': amount,
                    'TransactionReceipt': mpesa_receipt,
                    'TransactionCompletionDateTime': transaction_completion_datetime,
                    'IsPaymentSuccess': True
                }
            }
        else:
            payload = {
                'data': {
                    'ResultType': result_type,
                    'ResultCode': result_code,
                    'ResultDesc': result_desc,
                    'OriginatorConversationID': originator_conversation_id,
                    'ConversationID': mpesa_conversation_id,
                    'TransactionID': transaction_id,
                    'Amount': None,
                    'TransactionReceipt': transaction_id,
                    'TransactionCompletionDateTime': None,
                    'IsPaymentSuccess': False
                } 
            }

        response = requests.post(backend_callback_listener_endpoint, json=payload, headers=headers)
        #response.raise_for_status()
        #print(response.text)
        # if response.status_code != 200:
        #     return response.json()

        response_data = json.loads(response.text)
        
        print(response_data)

        if response.status_code == 200:
            logger_service.send_payments_error_message_to_slack('@everyone '+ 'M-Pesa B2C Callback data posted sucessully')
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'M-Pesa B2C Callback data posted sucessully',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
                }
            })

        else:
            logger_service.send_payments_error_message_to_slack('@everyone '+ 'Failed to post M-Pesa B2C callback data')
            return jsonify({
                'status': False,
                'status_code': 500,
                'message': 'Failed to post M-Pesa B2C callback data',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
            }
        })
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
                'status': False,
                'status_code': 500,
                'message': 'Failed to post M-Pesa B2C Payment callback data',
                'data': {
                    'result_code': result_code,
                    'result_desc': result_desc
                    #'amount': amount
            }
        })
    
#payments/b2c/payments/process
@app.route('/api/v1/payments/b2c/payments/timeout', methods=['POST'])
def listen_to_b2c_send_money_payment_queue_timeout():
    try:
        callback_data = request.get_json()
        
        print(callback_data)

        log_file = "Mpesa_B2C_Send_Money_Timeount_Response.json"
        with open(log_file, "a") as log:
            json.dump(callback_data, log)

        #message = 'Timeout data %s', callback_data
        message = "Timeout data received successfully"
        logger_service.send_payments_error_message_to_slack('@everyone '+ message)

        return jsonify({
            'status': True,
            'status_code': 200,
            'message': 'Timeout data received successfully',
            'data': ''
        })
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'status_code': 500,
            'message': 'Failed to save timeout data',
            'data': None
        })
    
@app.route('/api/v1/payments/crypto/send', methods=['POST'])
def process_asset_transfer():
    try:
        request_data = request.get_json()
        
        chain_id = request_data['chain']
        recipient_address = request_data['recipient_address']
        amount = request_data['amount']
        from_address = request_data['from_address']

        return web3_service.send_crypto_payment(chain_id, from_address, recipient_address, amount)
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'status_code': 500,
            'message': 'Failed to send asset',
            'data': None
    })

@app.route('/api/v1/brn/circulating_supply', methods=['GET']) 
def fetch_brn_circulating_supply():
    try:
        circulating_supply = api_service.get_circulating_supply()
        if circulating_supply is not None:
            return jsonify(circulating_supply)
        else:
            return None
    except:
        logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
        return jsonify({
            'status': False,
            'message': 'Service error',
            'data': None
        })