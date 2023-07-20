import os

class AjiraPayStreamConsts(object):
    kava_evm_testnet_rpc = 'https://evm.testnet.kava.io'
    kava_evm_testnet_archive_rpc = 'https://rpc.data-testnet.kava.io'
    kava_evm_tesnet_archive_http_archive = 'https://evm.data-testnet.kava.io'
    kava_evm_tesnet_archive_websocket_archive = 'wss://wevm.data-testnet.kava.io'
    kava_evm_testnet_json_rpc_endpoint = 'https://evm.data-testnet.kava.io'
    kava_evm_mainnet_rpc = 'https://evm.kava.io'
    kava_evm_endpoints= 'https://docs.kava.io/docs/public_api_endpoints/endpoints/'
    kava_evm_testnet_websocket_rpc = ''
    kava_evm_mainnet_websocket_rpc = 'wss://wevm.kava.io'
    KAVA_EVM_TESNET_CHAIN_ID = 2221
    KAVA_EVM_MAINNET_CHAIN_ID = 2222
    SLACK_WEBHOOK_URL = os.environ.get('SLACK_WEBHOOK_URL')

    kava_evm_testnet_stream_contract_address = '0xE1Ac6Ed23d398D0DFc5263De260Ec7946a652c6E'
    kava_evm_mainnet_stream_contract_address = ''