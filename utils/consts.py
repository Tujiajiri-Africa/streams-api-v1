import os
from dotenv import load_dotenv

load_dotenv()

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

    KAVA_MAINNET_NODIES_RPC = os.environ.get('KAVA_MAINNET_NODIES_RPC') #('KAVA_MAINNET_NODIES_RPC')
    KAVA_MAINNET_ANKR_KAVA_EVM_RPC = os.environ.get('ANKR_KAVA_EVM_RPC')
    KAVA_EVM_MAINNET_CHAINLIST_PUBLIC_RPC = "https://kava-evm.publicnode.com"

    kava_onfinanility_http_dev_rpc = os.environ.get('KAVA_HTTP_DEV_ONFINALITY_RPC')

    KAVA_EVM_TESNET_CHAIN_ID = 2221
    KAVA_EVM_MAINNET_CHAIN_ID = 2222

    ETHEREUM_MAINNET_CHAIN_ID = 1
    ETHEREUM_GOERLI_CHAIN_ID = 5

    OPTIMISM_MAINNET_CHAIN_ID = 10
    OPTIMISM_GOERLI_CHAIN_ID = 420

    ARBITRUM_ONE_GOERLI_TESTNET_CHAIN_ID = 421613
    ARBITRUM_ONE_MAINNET_CHAIN_ID = 42161

    BSC_MAINNET_CHAIN_ID = 56
    BSC_TESTNET_CHAIN_ID = 97

    POLYGON_MAINNET_CHAIN_ID = 137
    POLYGON_MUMBAI_CHAIN_ID = 80001

    AVALANCHE_MAINNET_CHAIN_ID = 43114
    AVALANCHE_TESTNET_CHAIN_ID = 43113

    CELO_MAINNET_CHAIN_ID = 42220
    CELO_TESTNET_CHAIN_ID = 44787

    LINEA_MAINNET_CHAIN_ID = 59144
    LINEA_TESTNET_CHAIN_ID = 59140

    BASE_MAINNET_CHAIN_ID = 8453
    BASE_SEPOLIA_CHAIN_ID = 84532

    cUSD_TOKEN_DECIMALS = 18

    ACTIVELY_SUPPORTED_CHAINS = [
        LINEA_TESTNET_CHAIN_ID,
        LINEA_MAINNET_CHAIN_ID,
        POLYGON_MAINNET_CHAIN_ID,
        ARBITRUM_ONE_MAINNET_CHAIN_ID,
        BSC_MAINNET_CHAIN_ID,
        CELO_MAINNET_CHAIN_ID,
        BASE_MAINNET_CHAIN_ID,
        BASE_SEPOLIA_CHAIN_ID
    ]

    SUPPORTED_PRICE_FEED_CHAINS = [
        ETHEREUM_MAINNET_CHAIN_ID,
        CELO_TESTNET_CHAIN_ID,
        CELO_MAINNET_CHAIN_ID
    ]

    ORACLE_BTC_BASE_ASSET = 'BTC',
    ORACLE_USDT_BASE_ASSET = 'USDT'
    ORACLE_USDC_BASE_ASSET ='USDC'
    ORACLE_CUSD_BASE_ASSET ='cUSD'
    ORACLE_ETH_BASE_ASSET = 'ETH'
    ORACLE_CELO_CELO_MAINNET_ASSET = 'CELO'
    ORACLE_CELO_BTC_MAINNET_ASSET = 'BTC_CELO'
    ORACLE_CELO_USDT_MAINNET_ASSET = 'USDT_CELO'
    ORACLE_CELO_USDC_MAINNET_ASSET = 'USDC_CELO'
    ORACLE_CELO_ETH_MAINNET_ASSET = 'ETH_CELO'
    ORACLE_CELO_CKES_MAINNET_ASSET = 'cKES'

    SUPPORTED_ORACLE_ASSETS = [
        ORACLE_BTC_BASE_ASSET,
        ORACLE_USDT_BASE_ASSET,
        ORACLE_USDC_BASE_ASSET,
        ORACLE_CUSD_BASE_ASSET,
        ORACLE_ETH_BASE_ASSET,
        ORACLE_CELO_CELO_MAINNET_ASSET,
        ORACLE_CELO_BTC_MAINNET_ASSET,
        ORACLE_CELO_USDT_MAINNET_ASSET,
        ORACLE_CELO_USDC_MAINNET_ASSET,
        ORACLE_CELO_ETH_MAINNET_ASSET,
        ORACLE_CELO_CKES_MAINNET_ASSET
    ]

    AJIRA_PAY_LINEA_TOKEN_CONTRACT_ADDRESS = "0x7324A70d1A70Cf0E9dAb2ea8335Ced1EC100bcF3"
    AJP_PRESALE_LINEA_CONTRACT_ADDRESS = "0x11819dEf2E9826a0da3BE2e9563a0F997F8a2419"
    AJP_PRESALE_LINEA_V2_CONTRACT_ADDRESS = "0x2a4dee993EA05B555Cf50e217D416cbFb34Ef58F"
    AJP_PRESALE_LINEA_V3_CONTRACT_ADDRESS = "0xe3E0BF03235C785b3cB8C5B3fC7e39AEf85dF7dF"

    VALID_PRESALE_PHASES = [0, 1, 2]

    cUSD_ASSET_ADDRESS_ON_CELO_MAINNET = "0x765DE816845861e75A25fCA122bb6898B8B1282a"
    cEUR_ASSET_ADDRESS_ON_CELO_MAINNET = "0xD8763CBa276a3738E6DE85b4b3bF5FDed6D6cA73"
    cREAL_ASSET_ADDRESS_ON_CELO_MAINNET = "0xe8537a3d056DA446677B9E9d6c5dB704EaAb4787"
    CELO_ASSET_ADDRESS_ON_CELO_MAINNET = "0x471EcE3750Da237f93B8E339c536989b8978a438"
    USDC_ASSET_ADDRESS_ON_CELO_MAINNET = "0xcebA9300f2b948710d2653dD7B07f33A8B32118C"
    USDT_ASSET_ADDRESS_ON_CELO_MAINNET = "0x48065fbBE25f71C9282ddf5e1cD6D6A887483D5e"
    cKES_ASSET_ADDRESS_ON_CELO_MAINNET = "0x456a3D042C0DbD3db53D5489e98dFb038553B0d0"

    SUPPORTED_ON_OFF_ASSETS_BY_ADDRESS = [
        cUSD_ASSET_ADDRESS_ON_CELO_MAINNET,
        cEUR_ASSET_ADDRESS_ON_CELO_MAINNET,
        cREAL_ASSET_ADDRESS_ON_CELO_MAINNET,
        CELO_ASSET_ADDRESS_ON_CELO_MAINNET,
        USDC_ASSET_ADDRESS_ON_CELO_MAINNET,
        USDT_ASSET_ADDRESS_ON_CELO_MAINNET,
        cKES_ASSET_ADDRESS_ON_CELO_MAINNET
    ]

    ESCROW_FUND_MANAGER_KEY = os.environ.get('ESCROW_FUND_MANAGER_KEY')
    ESCROW_FUND_MANAGER_ADDRESS = os.environ.get('ESCROW_FUND_MANAGER_ADDRESS')

    ESCROW_ADMIN_ACCOUNT_INFO = {
        'private_key': ESCROW_FUND_MANAGER_KEY,
        'address': ESCROW_FUND_MANAGER_ADDRESS
    }

    LINEA_GOERLI_SUBGRAPH_ENDPOINT = 'https://graph-query.goerli.linea.build/subgraphs/name/tujiajiri-africa/ajirapay-linea-goerli'
    LINEA_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-linea/v0.0.1" #"https://graph-query.linea.build/subgraphs/name/ajirapay-finance/ajirapay-linea-mainnet"
    #LINEA_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-linea/latest" #"https://graph-query.linea.build/subgraphs/name/ajirapay-finance/ajirapay-linea-mainnet"
    POLYGON_MATIC_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-polygon/v0.0.1" #'https://api.thegraph.com/subgraphs/name/tujiajiri-africa/ajirapay-polygon' 
    ARBITRUM_ONE_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-arbitrum/v0.0.1" #'https://api.thegraph.com/subgraphs/name/tujiajiri-africa/ajirapay-arbitrum'
    BSC_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-bsc/v0.0.1" #"https://thegraph.com/studio/subgraph/ajirapay-bsc"
    CELO_MAINNET_SUBGRAPH_ENDPOINT = "https://api.studio.thegraph.com/query/70054/ajirapay-celo/v0.0.1"

    SLACK_WEBHOOK_URL = os.environ.get('SLACK_WEBHOOK_URL')
    PAYMENTS_SLACK_WEBHOOK_URL = os.environ.get('PAYMENTS_SLACK_WEBHOOK_URL')

    OPTIMISM_MAINNET_RPC = os.environ.get('OPTIMISM_MAINNET_RPC')
    OPTIMISM_GOERLI_RPC = os.environ.get('OPTIMISM_GOERLI_RPC')

    ARBITRUM_MAINNET_RPC = os.environ.get('ARBITRUM_MAINNET_RPC')
    ARBITRUM_GOERLI_RPC = os.environ.get('ARBITRUM_GOERLI_RPC')

    CELO_MAINNET_RPC = os.environ.get('CELO_MAINNET_WEBSOCKET_RPC', 'wss://forno.celo.org/ws')#"https://api.tatum.io/v3/blockchain/node/celo-mainnet" #"wss://forno.celo.org/ws"#"https://rpc.ankr.com/celo" #
    CELO_HTTP_PROVIDER = os.environ.get('CELO_HTTP_PROVIDER', 'https://celo.drpc.org')#https://api.tatum.io/v3/blockchain/node/celo-mainnet'

    CELO_TESTNET_WEBSOCKET_RCP = os.environ.get("CELO_TESTNET_WEBSOCKET_RCP", "wss://alfajores-forno.celo-testnet.org/ws")
    CELO_TESTNET_HTTP_RPC = os.environ.get("CELO_TESTNET_HTTP_RPC", "https://alfajores-forno.celo-testnet.org")

    CELO_TESTNET_RPC = os.environ.get('CELO_TESTNET_RPC', 'https://alfajores-forno.celo-testnet.org')

    AVALANCHE_MAINNET_RPC = os.environ.get('AVALANCHE_MAINNET_RPC')
    AVALANCHE_TESTNET_RPC = os.environ.get('AVALANCHE_TESTNET_RPC')

    ETHEREUM_MAINNET_RPC = os.environ.get('ETHEREUM_MAINNET_RPC')
    ETHEREUM_GOERLI_RPC = os.environ.get('ETHEREUM_GOERLI_RPC')

    BSC_MAINNET_RPC = os.environ.get('BSC_MAINNET_RPC')
    BSC_TESTNET_RPC = os.environ.get('BSC_TESTNET_RPC')

    POLYGON_MAINNET_WS_RPC = os.environ.get('POLYGON_MAINNET_WS_RPC')
    POLYGON_MAINNET_HTTP_RPC = os.environ.get('POLYGON_MAINNET_HTTP_RPC')
    
    POLYGIN_MUMBAI_RPC = os.environ.get('POLYGIN_MUMBAI_RPC')

    LINEA_TESTNET_WS_RPC = os.environ.get('LINEA_TESTNET_WS_RPC')
    LINEA_MAINNET_WS_RPC = os.environ.get('LINEA_MAINNET_WS_RPC')

    LINEA_TESTNET_HTTP_RPC = os.environ.get('LINEA_TESTNET_HTTP_RPC')
    LINEA_MAINNET_HTTP_RPC = os.environ.get('LINEA_MAINNET_HTTP_RPC')

    KAVA_EVM_TESTNET_BSC_ADDRESS = ''
    KAVA_EVM_TESTNET_WKAVA_ADDRESS = '0x2898f7E4E5779462903b4ae31293f1271D7CBF01'
    KAVA_EVM_TESTNET_AJP_ADDRESS = '0xE0C16d6453CC587Ec8B98e02c90455Ca8dAFba1d'
    KAVA_EVM_TESTNET_USDC_ADDRESS = '0xf164a7cD5B9304608e1E9995a8AD51E2b24F56C8'
    KAVA_EVM_TESTNET_USDT_ADDRESS = '0x720015d5Bb066F033325B822Df41C2A7A6FacadB'
    KAVA_EVM_TESTNET_TEST_TOKEN_ADDRESS = '0xC1b56538487d90628dA077aB8763DfE8080beA37'

    #Linea Blockchain
    LINEA_TESTNET_V1_STREAM_VAULT_ADDRESS = "0xE6B06E3cBfDFe6AAc5e18C2eE1bFF53dFD276B39"
    LINEA_MAINNET_STREAM_VAULT_ADDRESS = "0x8749DD80580EAEd2fE38e3729030a6b1519591f7"


    kava_evm_testnet_stream_contract_address = '0xE1Ac6Ed23d398D0DFc5263De260Ec7946a652c6E'
    kava_evm_testnet_stream_contract_address_v2 = '0xDe6D37703cd63e398d19a35E20a527aa3Be52252'
    kava_evm_mainnet_stream_contract_address = ''
    kava_evm_testnet_stream_v1_contract_address = '0x7e45CFBB98021D4aB77aF5e801e763E22B0A65EB'
    kava_evm_testnet_v2_stream_contract_address = '0x6b344771A793E5Ac67867Fab6523d5A781083EeE'
    kava_evm_testnet_v3_stream_contract_address = '0x9c4C0f52b844B1978A2533B4b735E19248CD512e'

    kava_evm_testnet_v4_stream_contract_address = '0x24ad0d909FEB3d3C3d6A1CE1Ec494f5801690Eb1'
    kava_evm_testnet_protocol_manager_v1_contract_address = '0xeb6D5e9979C4f90381068A6b360768762DD45F3E'
    kava_evm_testnet_reward_escrow_v1_contract_address = '0xa861E61d915c574E3b5F0472D2bf8129D087862c'
    kava_evm_testnet_mock_ajp_v4_contract_address = '0x8c9FE2fA91e1Cbe5C1275ddEb2ba769b68d5Cc52'
    kava_evm_testnet_vesting_v1_contract_address = '0x1356889F864d3Fcf2463246a7B69Fa6d3B7676B8'

    KAVA_EVM_TESTNET_TOKEN_LOCKUP_V3_ADDRESS = "0x1F23674578026E80D22b4886a149AaEd1c298e26"
    KAVA_EVM_TESTNET_TOKEN_LOCKUP_V4_ADDRESS = "0xC07495E74d6C68068ABc5424030cDc09ca1225D7"
    KAVA_EVM_TESTNET_TOKEN_LOCKUP_V5_ADDRESS = "0xF86482eA26A7A1Bb2CfB30F69eD805caaD15d92B"

    celo_stream_vault_address_mainnet_v1 = "0xE19Dab2511C59341b37656F235F2A722953DcA09"

    kava_evm_testnet_stream_vault_v5 = '0xef1C83f2937c5a7111030206dF7FFf616706d7C0'

    kava_evm_mainnet_stream_vault_v1_contract_address = '0xd8FDE1F90895AB64E74efD376129Ae3e79F1B9f9'

    ethereum_mainnet_stream_contract_address = ''
    ethereum_goerli_stream_contract_address = ''

    arbitrum_one_mainnet_stream_contract_address = ''
    arbitrum_one_goerli_stream_contract_address = ''

    polygon_mainnet_stream_contract_address = '0x015E0622F4311eA67dEcB5b433EFd611EF7600c2'
    polygon_mumbai_stream_contract_address = ''

    polygon_pos_mainnet_reward_escrow_v2 = "0xbBDE2490f18D7662cc5D4d868cbBFca5B060C816"

    optimism_mainnet_stream_contract_address = ''
    optimism_goerli_stream_contract_address = ''

    avalanche_mainnet_stream_contract_address = ''
    avalanche_testnet_stream_contract_address = ''

    celo_mainnet_stream_contract_address = ''
    celo_testnet_stream_contract_address = ''

    bsc_mainnet_stream_contract_address = ''
    bsc_testnet_stream_contract_address = ''

    #V2 With Subgraph Implementation
    LINEA_GOERLI_TESTNET_STREAM_V2_ADDRESS = '0xd8FDE1F90895AB64E74efD376129Ae3e79F1B9f9'
    LINEA_MAINNET_STREAM_V2_CONTRACT_ADDRESS = "0xD2AA294B9A5097F4A09fd941eD0bE665bd85Eab2"
    POLYGON_POS_MAINNET_V2_STREAM_CONTRACT_ADDRESS = '0xe01f47646d1A30e829aeB4eDDa406A245E75C34B'
    ARBITRUM_ONE_STREAM_V2_CONTRACT_ADDRESS = '0x8749DD80580EAEd2fE38e3729030a6b1519591f7'
    BCS_MAINNET_STREAM_V2_CONTRACT_ADDRESS = "0xC64263285867A40A1fE9121DB57ECddaa55cab06"
    CELO_MAINNET_STREAM_V2_CONTRACT_ADDRESS = "0xfDC85eD86E7B67229Fc4AAC239D065fbeA35999f"

    #Chainlink Oracle Addresses
    CHAINLINK_ETH_MAINNET_USDT_USD_FEED_ADDRESS = '0x3E7d1eAB13ad0104d2750B8863b489D65364e32D'
    CHAINLINK_ETH_MAINNET_USDC_USD_FEED_ADDRESS = '0x8fFfFfd4AfB6115b954Bd326cbe7B4BA576818f6'
    CHAINLINK_ETH_MAINNET_BTC_USD_FEED_ADDRESS  = '0xF4030086522a5bEEa4988F8cA5B36dbC97BeE88c'
    CHAINLINK_ETH_MAINNET_ETH_USD_FEED_ADDRESS  = '0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419'
    CHAINLINK_CELO_MAINNET_cUSD_USD_FEED_ADDRESS = '0xe38A27BE4E7d866327e09736F3C570F256FFd048'
    CHAINLINK_CELO_MAINNET_CELO_USD_FEED_ADDRESS = '0x0568fD19986748cEfF3301e55c0eb1E729E0Ab7e'
    CHAINLINK_CELO_MAINNET_BTC_USD_FEED_ADDRESS = '0x128fE88eaa22bFFb868Bb3A584A54C96eE24014b'
    CHAINLINK_CELO_MAINNET_USDT_USD_FEED_ADDRESS = "0x5e37AF40A7A344ec9b03CCD34a250F3dA9a20B02"
    CHAINLINK_CELO_MAINNET_USDC_USD_FEED_ADDRESS = "0xc7A353BaE210aed958a1A2928b654938EC59DaB2"
    CHAINLINK_CELO_MAINNET_ETH_USD_FEED_ADDRESS = "0x1FcD30A73D67639c1cD89ff5746E7585731c083B"

    CHAINLINK_CELO_TESTNET_BTC_USD_PRICE_FEED_ADDRESS = "0xC0f1567a0037383068B1b269A81B07e76f99710c"
    CHAINLINK_CELO_TESTNET_CELO_USD_PRICE_FEED_ADDRESS = "0x022F9dCC73C5Fb43F2b4eF2EF9ad3eDD1D853946"
    CHAINLINK_CELO_TESTNET_ETH_USD_PRICE_FEED_ADDRESS = "0x7b298DA61482cC1b0596eFdb1dAf02C246352cD8"
    CHAINLINK_CELO_TESTNET_USDT_USD_PRICE_FEED_ADDRESS = "0x7bcB65B53D5a7FfD2119449B8CbC370c9058fd52"
    CHAINLINK_CELO_TESTNET_USDC_USD_PRICE_FEED_ADDRESS = "0x642Abc0c069dC5041dEA5bFC155D38D844779274"
    CHAINLINK_CELO_TESTNET_LINK_USD_PRICE_FEED_ADDRESS = "0x9E4e3D77b0302e93dA68633Ad370E3e8C9D84eea"

    CELO_MAINNET_PAYMENTS_ESCROW_CONTRACT_ADDRESS =  "0xA83D56Ad45C960630ab8754075d3Bc9391Ab642d"

    """
        Mpesa Constants
    """
    MPESA_COMMAND_ID_TYPE_SALARY_PAMYMENT = 'SalaryPayment'
    MPESA_COMMAND_ID_TYPE_BUSINESS_PAMYMENT = 'BusinessPayment'
    MPESA_COMMAND_ID_TYPE_PROMOTION_PAMYMENT = 'PromotionPayment'

    MPESA_ALLOWED_B2C_COMMAND_ID_TYPES = [
        MPESA_COMMAND_ID_TYPE_SALARY_PAMYMENT,
        MPESA_COMMAND_ID_TYPE_BUSINESS_PAMYMENT,
        MPESA_COMMAND_ID_TYPE_PROMOTION_PAMYMENT
    ]