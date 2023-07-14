from flask import Flask, request, json
from services.web3_service import Web3Service
from utils.consts import AjiraPayStreamConsts

app = Flask(__name__)

kava_evm_testnet_web3_service = Web3Service.get_web3_service_by_chain(chain=AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID)
kava_evm_mainnet_web3_service = Web3Service.get_web3_service_by_chain(chain=AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID)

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
            'code': 404,
            'data': {
                'id' : None
            }
        }
    
    return {
        'status': True,
        'code': 200,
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


@app.route('/api/streams/<user>/incoming', methods=['GET','POST'])
def get_incoming_streams(user):
    pass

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