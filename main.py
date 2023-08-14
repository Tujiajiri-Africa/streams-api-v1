from flask import Flask, request, json, jsonify
from flask_cors import CORS, cross_origin
from services.web3_service import Web3Service
from utils.consts import AjiraPayStreamConsts
from services.logger_service import LoggerService
import asyncio
import traceback
from web3 import Web3
import os
import pymysql.cursors
from services.db_service import DbService
import time
from datetime import datetime

app = Flask(__name__)

logger_service = LoggerService()
db_service = DbService()
web3_service = Web3Service()

headers = [
    'Access-Control-Allow-Headers',
    'Content-Type',
    'Access-Control-Allow-Headers'
]

CORS(app, allow_headers=headers, supports_credentials = False, resources={r"/api/*": {"origins": "*"}}) 

stream_types = {
    'outgoing': 'Outgoing',
    'incoming': 'Incoming'
}

stream_statuses = {
    'active': 'Active',
    'completed': 'Completed',
    'pending': 'Pending',
    'cancelled': 'Cancelled'
}

def get_er20_contract_from_address(chain, token_address):
    return web3_service.get_token_info(
        chain=chain, 
        token_address=token_address
    )

def load_stream_contract_by_chain(chain_id):
    return web3_service.get_stream_contract_by_chain(chain_id)

def compare_stream_durations(start_time, stop_time) -> str:
    now  = int(datetime.now().timestamp())
    start = int(start_time)
    status = ""
    stop = int(stop_time)

    try:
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

#{{BASE_URL/api/streams?user=<address>&chain_id=<chain_id>}}
@app.route('/api/v1/streams', methods=['GET'])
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
                print("TOTAL USER STREAMS: ", total_user_streams)
                if total_user_streams and total_user_streams > 0:
                    for index in range(0, int(total_user_streams)):
                        stream_data = stream_contract.functions.userPaymentStreams(user, index).call()
                        if stream_data is not None:
                            streamId = int(stream_data[10])
                            token_address = stream_data[2]
                            
                            remaining_balance = stream_contract.functions.getRemainingBalance(streamId).call()
                            sender_balance = stream_contract.functions.getSenderBalance(streamId).call()
                            recipient_balance = stream_contract.functions.getRecipientBalance(streamId).call()
                            total_amount_streamed = stream_contract.functions.getTotalAmountStreamed(streamId).call()

                            balances = {
                                'senderBalance': sender_balance,
                                'recipientBalance': recipient_balance,
                                'totalAmountStreamed': total_amount_streamed,
                                'remainingBalance': remaining_balance
                            }

                            token_info = get_er20_contract_from_address(chain_id, token_address)
                            if token_info is not None:
                                token_info['address'] = token_address
                            else:
                                token_info = None
                            stream_info = {
                                'streamId': stream_data[10], 
                                'deposit': stream_data[6],
                                #'ratePerSecond': stream_data[2],
                                #'remainingBalance': remaining_balance,
                                'createdAt': stream_data[3],
                                'startTime': stream_data[4],
                                'stopTime': stream_data[5],
                                'recipient': stream_data[1],
                                'sender': stream_data[0],
                                #'tokenAddress': token_address,
                                #'isEntity': stream_data[10],
                                'asset': token_info,
                                'withdrawnAmount': stream_data[7],
                                'protocolFeeAmount': stream_data[9],
                                'balances': balances,
                                'type': stream_types['outgoing'] if stream_data[0] == user else stream_types['incoming']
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
def get_stream_by_id(id):
    try:
        chain_id = request.args.get('chain_id')
        stream_contract = load_stream_contract_by_chain(chain_id)
        if stream_contract is not None:

            stream_info = stream_contract.functions.getStream(id).call()
        
            if stream_info is not None:
                streamId = stream_info[2]
                sender = stream_info[0]
                recipient = stream_info[1]
                start_time = stream_info[5]
                stop_time = stream_info[6]

                sender_balance = stream_contract.functions.balanceOf(streamId, sender).call()
                recipient_balance = stream_contract.functions.balanceOf(streamId, recipient).call()
                delta = stream_contract.functions.deltaOf(streamId).call()
                remaining_balance = stream_contract.functions.getRemainingBalance(streamId).call()
                is_active = stream_contract.functions.streamIsActive(streamId).call()

                user = request.args.get('user')
                if user:
                    active_balance = stream_contract.functions.balanceOf(streamId, user).call()
                else:
                    active_balance = None

                if active_balance is not None:
                    withdrawable = True if int(active_balance) > 0 else False
                else:
                    withdrawable = None

                status = compare_stream_durations(start_time, stop_time)

                return jsonify({
                    'message': 'Success',
                    'data': {
                        'sender': sender,
                        'recipient': recipient,
                        'streamId': streamId,
                        'deposit': stream_info[3],
                        'tokenAddress': stream_info[4],
                        'startTime': start_time,
                        'stopTime': stop_time,
                        'remainingBalance': remaining_balance,
                        #'remainingBalance': stream_info[7],
                        'ratePerSecond': stream_info[8],
                        'createdAt': stream_info[9],
                        'delta': delta,
                        'status': status,
                        'isActive': is_active,
                        'type': stream_types['outgoing'] if sender == user else stream_types['incoming'],
                        'canWithDraw': withdrawable,
                        'balances': {
                            'senderBalance': sender_balance,
                            'recipientBalance': recipient_balance,
                            'currentBalance': active_balance
                        }
                    }
                })
            else:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'data': [],
                    'message' : 'No data'
                })
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
