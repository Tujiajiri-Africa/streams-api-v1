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

    ETHEREUM_MAINNET_CHAIN_ID = 1
    ETHEREUM_GOERLI_CHAIN_ID = ''

    OPTIMISM_MAINNET_CHAIN_ID = ''
    OPTIMISM_GOERLI_CHAIN_ID = ''

    ARBITRUM_ONE_GOERLI_TESTNET_CHAIN_ID = ''
    ARBITRUM_ONE_MAINNET_CHAIN_ID = ''

    BSC_MAINNET_CHAIN_ID = ''
    BSC_TESTNET_CHAIN_ID = ''

    POLYGON_MAINNET_CHAIN_ID = ''
    POLYGON_MUMBAI_CHAIN_ID = ''

    AVALANCHE_MAINNET_CHAIN_ID = ''
    AVALANCHE_TESTNET_CHAIN_ID = ''

    CELO_MAINNET_CHAIN_ID = ''
    CELO_TESTNET_CHAIN_ID = ''

    SLACK_WEBHOOK_URL = os.environ.get('SLACK_WEBHOOK_URL')

    OPTIMISM_MAINNET_RPC = os.environ.get('OPTIMISM_MAINNET_RPC')
    OPTIMISM_GOERLI_RPC = os.environ.get('OPTIMISM_GOERLI_RPC')

    ARBITRUM_MAINNET_RPC = os.environ.get('ARBITRUM_MAINNET_RPC')
    ARBITRUM_GOERLI_RPC = os.environ.get('ARBITRUM_GOERLI_RPC')

    CELO_MAINNET_RPC = os.environ.get('CELO_MAINNET_RPC')
    CELO_TESTNET_RPC = os.environ.get('CELO_TESTNET_RPC')

    AVALANCHE_MAINNET_RPC = os.environ.get('AVALANCHE_MAINNET_RPC')
    AVALANCHE_TESTNET_RPC = os.environ.get('AVALANCHE_TESTNET_RPC')

    ETHEREUM_MAINNET_RPC = os.environ.get('ETHEREUM_MAINNET_RPC')
    ETHEREUM_GOERLI_RPC = os.environ.get('ETHEREUM_GOERLI_RPC')

    BSC_MAINNET_RPC = os.environ.get('BSC_MAINNET_RPC')
    BSC_TESTNET_RPC = os.environ.get('BSC_TESTNET_RPC')

    POLYGON_MAINNET_RPC = os.environ.get('POLYGON_MAINNET_RPC')
    POLYGIN_MUMBAI_RPC = os.environ.get('POLYGIN_MUMBAI_RPC')

    kava_evm_testnet_stream_contract_address = '0xE1Ac6Ed23d398D0DFc5263De260Ec7946a652c6E'
    kava_evm_testnet_stream_contract_address_v2 = '0xDe6D37703cd63e398d19a35E20a527aa3Be52252'
    kava_evm_mainnet_stream_contract_address = ''

    ethereum_mainnet_stream_contract_address = ''
    ethereum_goerli_stream_contract_address = ''

    arbitrum_one_mainnet_stream_contract_address = ''
    arbitrum_one_goerli_stream_contract_address = ''

    polygon_mainnet_stream_contract_address = ''
    polygon_mumbai_stream_contract_address = ''

    optimism_mainnet_stream_contract_address = ''
    optimism_goerli_stream_contract_address = ''

    avalanche_mainnet_stream_contract_address = ''
    avalanche_testnet_stream_contract_address = ''

    celo_mainnet_stream_contract_address = ''
    celo_testnet_stream_contract_address = ''

    bsc_mainnet_stream_contract_address = ''
    bsc_testnet_stream_contract_address = ''