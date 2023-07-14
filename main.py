from flask import Flask, request, json
from services.web3_service import Web3Service
from utils.consts import AjiraPayStreamConsts

app = Flask(__name__)

kava_evm_testnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID)

kava_evm_mainnet_stream_contract = Web3Service.get_stream_contract_by_chain(
    chain=AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID)

stream_types = {
    'outgoing': 'outgoing',
    'incoming': 'incoming'
}
@app.route('/')
def home():
    return {
        'status': 'Active'
    }

@app.route('/api/stream/<int:id>', methods=['GET', 'POST'])
def get_stream_data(id):
    if id is None:
        return {
            'status': False,
            'status_code': 200,
            'data': {
                'id' : None
            }
        }
    
    return {
        'status': True,
        'status_code': 200,
        'data' : {
            'id': id
        }

    }

@app.route('/streams', methods=['GET', 'POST'])
def get_streams_by_chain():
    chain = request.args.get('chain')
    if chain == AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID:
        pass
    elif chain == AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID:
        pass
    else:
        return {
            'status': False,
            'data' : 'Error, no chain data'
        }

#{{BASE_URL/api/streams?user=<address>}}
@app.route('/api/streams', methods=['GET'])
def get_user_stream_data():
    user = request.args.get('user')
    data = []
    if user:
        total_user_streams = kava_evm_testnet_stream_contract.functions.totalUserStreams(user).call()
        if total_user_streams and total_user_streams > 0:
            for index in range(0, int(total_user_streams)):
                stream_data = kava_evm_testnet_stream_contract.functions.userPaymentStreams(user, index).call()
                print(stream_data)
                if stream_data is not None:
                        stream_info = {
                            #streamId, deposit, , ratePerSecond, remainingBalance, createdAt, startTime, stopTime, recipient, sender, tokenAddress, isEntity
                            'id': stream_data[0], 
                            'deposit': stream_data[1],
                            'remaining_balance': stream_data[3],
                            'token_address': stream_data[9],
                            'sender': stream_data[8],
                            'recipient': stream_data[7],
                            'rate_per_second': stream_data[2],
                            'created_at': stream_data[4],
                            'start_time': stream_data[5],
                            'stop_time': stream_data[6],
                            'isEntity': stream_data[10],
                            'type': stream_types['outgoing'] if stream_data[8] == user else stream_types['incoming']
                        }

                        data.append(stream_info)
        return {
            'status': True,
            'status_code': 200,
            'data': data
        }
             
    else:
        return {
            'status': False,
            'status_code': 200,
            'data': None
        }
             
@app.route('/api/streams/<user>/outgoing', methods=['GET','POST'])
def get_outgoing_streams(user):
    pass

@app.route('/api/streams/<user>/cancelled', methods=['GET','POST'])
def get_cancelled_streams(user):
    pass

@app.route('/api/streams/<user>/active', methods=['GET','POST'])
def get_active_streams(user):
    pass

@app.route('/api/streams/<user>/completed', methods=['GET','POST'])
def get_completed_streams(user):
    pass