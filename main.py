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

#connection = db_service.get_connection()

headers = [
    'Access-Control-Allow-Headers',
    'Content-Type',
    'Access-Control-Allow-Headers'
]

CORS(app, allow_headers=headers, supports_credentials = False, resources={r"/api/*": {"origins": "*"}}) 

kava_evm_testnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID)

kava_evm_mainnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID)

ethereum_mainnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.ETHEREUM_MAINNET_CHAIN_ID)

optimism_mainnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.OP)

print(kava_evm_testnet_stream_contract.functions.owner().call())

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
        #send this data to db 
        #alert on slack
        #
        if streamData:
            print("NEW STREAM CREATED", streamData)
            # with connection:
            #     with connection.cursor() as cursor:
            #         sql = "INSERT INTO `testnet_kava_evm_streams` (`stream_id`, `password`) VALUES (%s, %s)"
            #         cursor.execute(sql, ('webmaster@python.org', 'very-secret'))

            #     connection.commit()

            #     with connection.cursor() as cursor:
            #         # Read a single record
            #         sql = "SELECT `id`, `password` FROM `users` WHERE `email`=%s"
            #         cursor.execute(sql, ('webmaster@python.org',))
            #         result = cursor
        else:
            print("No stream data")
        
    except:
        traceback.print_exc()

async def listen_to_new_testnet_stream_creation(event_filter, poll_interval):
    try:
        while True:
            for InitiateCreeateStream in event_filter.get_new_entries():
                handle_new_stream_creation_event(InitiateCreeateStream)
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
    new_stream_testnet_event_filter = kava_evm_testnet_stream_contract.events.InitiateCreeateStream.createFilter(fromBlock='latest')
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

#{{BASE_URL/api/streams?user=<address>}}
@app.route('/api/streams', methods=['GET'])
def get_user_stream_data():
    user = request.args.get('user')
    data = []
    if user:
        try:
            total_user_streams = kava_evm_testnet_stream_contract.functions.totalUserStreams(user).call()
            print("TOTAL USER STREAMS: ", total_user_streams)
            if total_user_streams and total_user_streams > 0:
                for index in range(0, int(total_user_streams)):
                    stream_data = kava_evm_testnet_stream_contract.functions.userPaymentStreams(user, index).call()
                #print(stream_data)
                    if stream_data is not None:
                        stream_info = {
                            #streamId, deposit, , ratePerSecond, remainingBalance, createdAt, startTime, stopTime, recipient, sender, tokenAddress, isEntity
                            'streamId': stream_data[0], 
                            'deposit': stream_data[1],
                            'ratePerSecond': stream_data[2],
                            'remainingBalance': stream_data[3],
                            'createdAt': stream_data[4],
                            'startTime': stream_data[5],
                            'stopTime': stream_data[6],
                            'recipient': stream_data[7],
                            'sender': stream_data[8],
                            'tokenAddress': stream_data[9],
                            'isEntity': stream_data[10],
                            'type': stream_types['outgoing'] if stream_data[8] == user else stream_types['incoming']
                        }

                        data.append(stream_info)
                
                data.sort(key=lambda element: element['createdAt'], reverse=True)
                return {
                    'status': True,
                    'status_code': 200,
                    'data': data#.sort(reverse=True)
                }
            else:
                return {
                    'status': True,
                    'status_code': 200,
                    'data': []
                }
        except:
            traceback.print_exc()
            return {
                'status': False,
                'status_code': 200,
                'data': None
        }
    else:
        return {
            'status': False,
            'status_code': 200,
            'data': None
        }

#Get stream info by stream id
#{{BASE_URI}}/api/stream/id/details?user=address
@app.route('/api/stream/<int:id>/details', methods=['GET'])
def get_stream_by_id(id):
    try:
        # exists = kava_evm_testnet_stream_contract.functions.isActive(id)
        # if exists:
        #     pass
        stream_info = kava_evm_testnet_stream_contract.functions.getStream(id).call()
        
        if stream_info is not None:
            streamId = stream_info[2]
            sender = stream_info[0]
            recipient = stream_info[1]
            start_time = stream_info[5]
            stop_time = stream_info[6]

            sender_balance = kava_evm_testnet_stream_contract.functions.balanceOf(streamId, sender).call()
            recipient_balance = kava_evm_testnet_stream_contract.functions.balanceOf(streamId, recipient).call()
            delta = kava_evm_testnet_stream_contract.functions.deltaOf(streamId).call()
            remaining_balance = kava_evm_testnet_stream_contract.functions.getRemainingBalance(streamId).call()
            is_active = kava_evm_testnet_stream_contract.functions.streamIsActive(streamId).call()

            user = request.args.get('user')
            if user:
                active_balance = kava_evm_testnet_stream_contract.functions.balanceOf(streamId, user).call()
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
            return jsonify('data', 'none')
    except Exception as e:
        traceback.print_exc()
        logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

@app.route('/api/v1/streams', methods=['GET'])
def fetch_streams_by_chain():
    user = request.args.get('user')
    chain_id = request.args.get('chain')

    if user and chain_id:
        try:
            contract = get_stream_contract_by_chain(chain_id)
            total_user_streams = contract.functions.totalUserStreams(user).call()
            user_stream_data = kava_evm_testnet_stream_contract.functions.user
        except:
            pass