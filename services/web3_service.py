from py_singleton import singleton

from web3 import Web3
from web3.middleware import construct_sign_and_send_raw_middleware, geth_poa_middleware
from utils.consts import AjiraPayStreamConsts

from artifacts.abis.kava_stream_testnet import kava_testnet_stream_abi
from artifacts.abis.kava_evm_stream_mainnet_v1_abi import kava_evm_mainnet_stream_vault_v1_abi
from artifacts.abis.kava_stream_testnet_v2 import kava_testnet_v2_stream_abi
from artifacts.abis.kava_evm_testnet_stream import kava_evm_testnet_stream_v1_contract_abi
from artifacts.abis.kava_evm_testnet_stream_v2 import kava_evm_tetsnet_stream_v2_abi
from artifacts.abis.kava_evm_stream_testnet_abi_v3 import kava_evm_testnet_v3_stream_abi
from artifacts.abis.kava_evm_testnet_stream_v4 import kava_evm_testnet_stream_v4_abi
from artifacts.abis.kava_evm_testnet_stream_vault_v5_abi import kava_evm_testnet_stream_vault_v5_abi
from artifacts.abis.kava_evm_testnet_token_lockup_v5 import kava_evm_testnet_token_lockup_v5_abi

from artifacts.abis.arbitrum_one_stream_mainnet import arbitrum_one_mainnet_stream_abi
from artifacts.abis.arbitrim_one_stream_testnet import arbitrum_one_testnet_stream_abi

from artifacts.abis.avalanche_stream_mainnet import avalanche_mainnet_stream_abi
from artifacts.abis.avalanche_stream_testnet import avalanche_testnet_stream_abi

from artifacts.abis.bsc_stream_mainnet import bsc_mainnet_stream_abi
from artifacts.abis.bsc_stream_testnet import bsc_testnet_stream_abi

from artifacts.abis.celo_mainnet_v1_stream_vault import celo_stream_vault_v1_mainnet_abi
from artifacts.abis.celo_stream_testnet import celo_testnet_stream_abi

from artifacts.abis.ethereum_stream_mainnet import ethereum_mainnet_stream_abi
from artifacts.abis.ethereum_stream_goerli import ethereum_goerli_stream_abi

from artifacts.abis.optimism_stream_mainnet import optimism_mainnet_stream_abi
from artifacts.abis.optimism_stream_goerli import optimism_goerli_stream_abi

from artifacts.abis.polygon_stream_mainnet import polygon_mainnet_stream_abi
from artifacts.abis.polygon_stream_mumbai import polygon_mumbai_stream_abi

#Linea
from artifacts.abis.linea_testnet_v1_stream_vault import linea_testnet_v1_stream_vault_abi
from artifacts.abis.linea_mainnet_v1_stream_vault import linea_mainnet_v1_stream_vault_abi

#Presale and Official AJP Token on Linea
from artifacts.abis.linea_presale.ajirapay_token_abi import ajirapay_token_abi
from artifacts.abis.linea_presale.linea_presale_contract import linea_presale_contract_abi

#V2 presale contract on Linea
from artifacts.abis.linea_presale.presale_v2.v2_presale_contract_abi import v2_presale_contract_abi

#V3 presale contract on Linea
from artifacts.abis.linea_presale.presale_v3.v3_presale_contract_abi import v3_presale_contract_abi

#V2 from subgraph
from artifacts.abis.linea_testnet_stream_v2_from_subgraph import linea_testnet_stream_v2_abi_from_subgraph
from artifacts.abis.linea_mainnet_v2_stream_contract_abi_with_subgraph_implementation import linea_mainnet_v2_stream_abi_from_subgraph
from artifacts.abis.polygon_pos_v2_stream_contract_abi_with_subgraph import polygon_pos_v2_stream_contract_abi_subgrah_impl
from artifacts.abis.arbitrum_one_stream_v2_contract_abi_with_subgraph_impl import arbitrum_one_stream_v2_contract_abi_with_subgraph_impl
from artifacts.abis.bsc_mainnet_v2_stream_contract import bsc_mainnet_v2_stream_contract_abi
from artifacts.abis.oracles.cUSD_USD_celo_mainnet_priceFeed_contract_abi import cUSD_USD_celo_mainnet_price_feed_abi
from artifacts.abis.token_streaming_v2.celo_mainnet.celo_mainnet_v2_stream_contract_abi_with_subgraph import celo_mainnet_v2_stream_contract_abi_with_subgraph_implementation

from artifacts.abis.erc20_abi import erc20_contract_abi

#Oracle ABIs
from artifacts.abis.oracles.mainnet_usdt_usd_priceFeed import chainlink_eth_mainnet_usdt_usd_price_feed_abi
from artifacts.abis.on_off_ramp.celo_mainnet_payment_escrow_abi import celo_on_and_off_ramps_payment_escrow_contract_abi
from artifacts.abis.on_off_ramp.cUSD_contract_abi_on_celo_mainnet import cUSD_contract_abi_on_celo_mainnet

from flask import jsonify

import traceback
from services.logger_service import LoggerService

logger_service = LoggerService()
#web3==6.17.2
#Werkzeug==2.3.7
#web3==6.5.0
chains = {
    'kava_evm_mainnet': AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID,
    'kava_evm_testnet': AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID,

    'ethereum_mainnet': AjiraPayStreamConsts.ETHEREUM_MAINNET_CHAIN_ID,
    'ethereum_goerli': AjiraPayStreamConsts.ETHEREUM_GOERLI_CHAIN_ID,

    'optimism_mainnet': AjiraPayStreamConsts.OPTIMISM_MAINNET_CHAIN_ID,
    'optimism_goerli': AjiraPayStreamConsts.OPTIMISM_GOERLI_CHAIN_ID,

    'arbitrum_one_mainnet': AjiraPayStreamConsts.ARBITRUM_ONE_MAINNET_CHAIN_ID,
    'arbitrum_one_goerli': AjiraPayStreamConsts.ARBITRUM_ONE_GOERLI_TESTNET_CHAIN_ID,

    'polygon_mainnet': AjiraPayStreamConsts.POLYGON_MAINNET_CHAIN_ID,
    'polygon_mumbai': AjiraPayStreamConsts.POLYGON_MUMBAI_CHAIN_ID,

    'avalanche_mainnet': AjiraPayStreamConsts.AVALANCHE_MAINNET_CHAIN_ID,
    'avalanche_testnet': AjiraPayStreamConsts.AVALANCHE_TESTNET_CHAIN_ID,

    'celo_mainnet': AjiraPayStreamConsts.CELO_MAINNET_CHAIN_ID,
    'celo_testnet': AjiraPayStreamConsts.CELO_TESTNET_CHAIN_ID,

    'bsc_mainnet': AjiraPayStreamConsts.BSC_MAINNET_CHAIN_ID,
    'bsc_testnet': AjiraPayStreamConsts.BSC_TESTNET_CHAIN_ID,

    'linea_mainnet': AjiraPayStreamConsts.LINEA_MAINNET_CHAIN_ID,
    'linea_testnet': AjiraPayStreamConsts.LINEA_TESTNET_CHAIN_ID
}

@singleton
class Web3Service(object):
    @staticmethod
    def get_rpc_by_chain(chain):
        try:
            if chain == chains['kava_evm_mainnet']:
                #return AjiraPayStreamConsts.KAVA_MAINNET_NODIES_RPC
                return AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAINLIST_PUBLIC_RPC
                #return AjiraPayStreamConsts.KAVA_MAINNET_ANKR_KAVA_EVM_RPC
                #return AjiraPayStreamConsts.kava_evm_mainnet_websocket_rpc#kava_evm_mainnet_rpc
            elif chain == chains['kava_evm_testnet']:
                return AjiraPayStreamConsts.kava_evm_testnet_rpc #kava_evm_tesnet_archive_websocket_archive
            elif chain == chains['ethereum_mainnet']:
                return AjiraPayStreamConsts.ETHEREUM_MAINNET_RPC
            elif chain == chains['ethereum_goerli']:
                return AjiraPayStreamConsts.ETHEREUM_GOERLI_RPC
            elif chain == chains['optimism_mainnet']:
                return AjiraPayStreamConsts.OPTIMISM_MAINNET_RPC
            elif chain == chains['optimism_goerli']:
                return AjiraPayStreamConsts.OPTIMISM_GOERLI_RPC
            elif chain == chains['arbitrum_one_mainnet']:
                return AjiraPayStreamConsts.ARBITRUM_MAINNET_RPC
            elif chain == chains['arbitrum_one_goerli']:
                return AjiraPayStreamConsts.ARBITRUM_GOERLI_RPC
            elif chain == chains['bsc_mainnet']:
                return AjiraPayStreamConsts.BSC_MAINNET_RPC
            elif chain == chains['bsc_testnet']:
                return AjiraPayStreamConsts.BSC_TESTNET_RPC
            elif chain == chains['avalanche_mainnet']:
                return AjiraPayStreamConsts.AVALANCHE_MAINNET_RPC
            elif chain == chains['avalanche_testnet']:
                return AjiraPayStreamConsts.AVALANCHE_TESTNET_RPC
            elif chain == chains['celo_mainnet']:
                return AjiraPayStreamConsts.CELO_HTTP_PROVIDER #CELO_MAINNET_RPC
            elif chain == chains['celo_testnet']:
                return AjiraPayStreamConsts.CELO_TESTNET_WEBSOCKET_RCP
            elif chain == chains['polygon_mainnet']:
                return AjiraPayStreamConsts.POLYGON_MAINNET_HTTP_RPC #POLYGON_MAINNET_WS_RPC
            elif chain == chains['polygon_mumbai']:
                return AjiraPayStreamConsts.POLYGIN_MUMBAI_RPC
            elif chain == chains['linea_testnet']:
                return AjiraPayStreamConsts.LINEA_TESTNET_HTTP_RPC
            elif chain == chains['linea_mainnet']:
                return AjiraPayStreamConsts.LINEA_MAINNET_HTTP_RPC #LINEA_MAINNET_WS_RPC
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    @staticmethod
    def get_web3_service_by_chain(chain):
        rpc = Web3Service.get_rpc_by_chain(chain=int(chain))
        try:
            if rpc is not None:
                if chain == chains['celo_mainnet'] or chain == chains['celo_testnet']:# or chain == chains['linea_mainnet']: polygon_mainnet chains['ethereum_mainnet'] or chain == 
                    #return Web3(Web3.WebsocketProvider(rpc, websocket_timeout=600))
                    w3 = Web3(Web3.HTTPProvider(rpc))
                    w3.middleware_onion.inject(geth_poa_middleware, layer=0)
                    return w3
                
                return Web3(Web3.HTTPProvider(rpc))
            else:
                print("NO RPC DETECTED")
                return None
                # if chain == chains['polygon_mainnet'] or chain == chains['linea_testnet'] or chain == chains['kava_evm_mainnet']:
                #     return Web3(Web3.HTTPProvider(rpc))
                # return Web3(Web3.WebsocketProvider(rpc, websocket_timeout=600))
                #return Web3(Web3.HTTPProvider(AjiraPayStreamConsts.kava_onfinanility_http_dev_rpc))
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        
    @staticmethod
    def get_stream_contract_by_chain(chain):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain)
            if web3_service is not None:
                if chain == chains['kava_evm_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.kava_evm_mainnet_stream_vault_v1_contract_address,
                        abi=kava_evm_mainnet_stream_vault_v1_abi
                    )
                elif chain == chains['kava_evm_testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        #address = AjiraPayStreamConsts.kava_evm_testnet_stream_contract_address,
                        #abi=kava_testnet_stream_abi)
                        #address = AjiraPayStreamConsts.kava_evm_testnet_stream_contract_address_v2,
                        #abi=kava_testnet_v2_stream_abi
                        #address=AjiraPayStreamConsts.kava_evm_testnet_stream_v1_contract_address,
                        #abi=kava_evm_testnet_stream_v1_contract_abi
                        #address=AjiraPayStreamConsts.kava_evm_testnet_v2_stream_contract_address,
                        #abi=kava_evm_tetsnet_stream_v2_abi

                        #address=AjiraPayStreamConsts.kava_evm_testnet_v3_stream_contract_address,
                        #abi=kava_evm_testnet_v3_stream_abi

                        #address=AjiraPayStreamConsts.kava_evm_testnet_v4_stream_contract_address,
                        #abi=kava_evm_testnet_stream_v4_abi
                        address = AjiraPayStreamConsts.kava_evm_testnet_stream_vault_v5,
                        abi = kava_evm_testnet_stream_vault_v5_abi
                    )
                elif chain == chains['ethereum_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address = AjiraPayStreamConsts.ethereum_mainnet_stream_contract_address,
                        abi = ethereum_mainnet_stream_abi
                    )
                elif chain == chains['ethereum_goerli']:
                    active_stream_contract = web3_service.eth.contract(
                        address = AjiraPayStreamConsts.ethereum_goerli_stream_contract_address,
                        abi=ethereum_goerli_stream_abi
                    )
                elif chain == chains['polygon_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.polygon_mainnet_stream_contract_address,
                        abi=polygon_mainnet_stream_abi
                    )
                elif chain == chains['polygon_mumbai']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.polygon_mainnet_stream_contract_address,
                        abi=polygon_mumbai_stream_abi
                    )
                elif chain == chains['avalanche_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.avalanche_mainnet_stream_contract_address,
                        abi=avalanche_mainnet_stream_abi
                    )
                elif chain == chains['avalanche_testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.avalanche_testnet_stream_contract_address,
                        abi=avalanche_testnet_stream_abi
                    )
                elif chain == chains['optimism_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.optimism_mainnet_stream_contract_address,
                        abi=optimism_mainnet_stream_abi
                    )
                elif chain == chains['optimism_goerli']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.optimism_goerli_stream_contract_address,
                        abi=optimism_goerli_stream_abi
                    )
                elif chain == chains['celo_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.celo_stream_vault_address_mainnet_v1,
                        abi=celo_stream_vault_v1_mainnet_abi
                    )
                elif chain == chains['celo_testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.celo_testnet_stream_contract_address,
                        abi=celo_testnet_stream_abi
                    )
                elif chain == chains['bsc_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.bsc_mainnet_stream_contract_address,
                        abi=bsc_testnet_stream_abi
                    )
                elif chain == chains['bsc_testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.bsc_testnet_stream_contract_address,
                        abi=bsc_testnet_stream_abi
                    )
                elif chain == chains['arbitrum_one_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.arbitrum_one_mainnet_stream_contract_address,
                        abi=arbitrum_one_mainnet_stream_abi
                    )
                elif chain == chains['arbitrum_one_goerli']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.arbitrum_one_mainnet_stream_contract_address,
                        abi=arbitrum_one_testnet_stream_abi
                    )
                elif chain == chains['linea_testnet']:
                     active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.LINEA_TESTNET_V1_STREAM_VAULT_ADDRESS,
                        abi=linea_testnet_v1_stream_vault_abi
                    )
                elif chain == chains['linea_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.LINEA_MAINNET_STREAM_VAULT_ADDRESS,
                        abi=linea_mainnet_v1_stream_vault_abi
                    )
                else:
                    active_stream_contract = None
                return active_stream_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    @staticmethod
    def get_token_lockup_contract_by_chain(chain):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain)
            if web3_service is not None:
                if chain == chains['kava_evm_testnet']:
                    active_token_lockup_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.KAVA_EVM_TESTNET_TOKEN_LOCKUP_V5_ADDRESS,
                        abi=kava_evm_testnet_token_lockup_v5_abi
                    )
                else:
                    active_token_lockup_contract = None
                return active_token_lockup_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    @staticmethod
    def get_token_info(chain, token_address):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain)
            contract = web3_service.eth.contract(address=token_address, abi=erc20_contract_abi)
            name = contract.functions.name().call()
            symbol = contract.functions.symbol().call()
            decimals = contract.functions.decimals().call()
            total_supply = contract.functions.totalSupply().call()
            formated_supply = None

            if total_supply > 0:
                formated_supply = int(total_supply / (10 ** decimals))

            ticker = {
                'name': name,
                'symbol': symbol,
                'decimals': decimals,
                'total_supply': formated_supply
             }
            
            return ticker
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    @staticmethod
    def get_v2_stream_contract_by_chain(chain_id):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain_id)
            if web3_service is not None:
                if chain_id == chains['linea_testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.LINEA_GOERLI_TESTNET_STREAM_V2_ADDRESS,
                        abi=linea_testnet_stream_v2_abi_from_subgraph
                    )
                elif chain_id == chains['linea_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.LINEA_MAINNET_STREAM_V2_CONTRACT_ADDRESS,
                    abi=linea_mainnet_v2_stream_abi_from_subgraph
                    )
                elif chain_id == chains['polygon_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.POLYGON_POS_MAINNET_V2_STREAM_CONTRACT_ADDRESS,
                    abi=polygon_pos_v2_stream_contract_abi_subgrah_impl
                    )
                elif chain_id == chains['arbitrum_one_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.ARBITRUM_ONE_STREAM_V2_CONTRACT_ADDRESS,
                    abi=arbitrum_one_stream_v2_contract_abi_with_subgraph_impl
                    )
                elif chain_id == chains['bsc_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.BCS_MAINNET_STREAM_V2_CONTRACT_ADDRESS,
                        abi=bsc_mainnet_v2_stream_contract_abi
                    )
                elif chain_id == chains['celo_mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CELO_MAINNET_STREAM_V2_CONTRACT_ADDRESS,
                        abi=celo_mainnet_v2_stream_contract_abi_with_subgraph_implementation
                    )
                else:
                    active_stream_contract = None
                return active_stream_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    
    @staticmethod
    def get_oracle_contract_by_chain_and_base_asset(chain_id, base_asset):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain_id)
            if web3_service is not None:
                #if chain_id == chains['ethereum_mainnet']:
                if base_asset == AjiraPayStreamConsts.ORACLE_USDT_BASE_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_ETH_MAINNET_USDT_USD_FEED_ADDRESS,
                        abi=chainlink_eth_mainnet_usdt_usd_price_feed_abi
                )
                elif base_asset == AjiraPayStreamConsts.ORACLE_BTC_BASE_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_ETH_MAINNET_BTC_USD_FEED_ADDRESS,
                        abi=chainlink_eth_mainnet_usdt_usd_price_feed_abi
                    )
                elif base_asset == AjiraPayStreamConsts.ORACLE_ETH_BASE_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_ETH_MAINNET_ETH_USD_FEED_ADDRESS,
                        abi=chainlink_eth_mainnet_usdt_usd_price_feed_abi
                    )
                elif base_asset == AjiraPayStreamConsts.ORACLE_USDC_BASE_ASSET:
                    oracle_contract = web3_service.eth.contract(
                    address=AjiraPayStreamConsts.ORACLE_USDC_BASE_ASSET,
                    abi=chainlink_eth_mainnet_usdt_usd_price_feed_abi
                )
                    
                elif base_asset == AjiraPayStreamConsts.ORACLE_CUSD_BASE_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_cUSD_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_CELO_MAINNET_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_CELO_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_BTC_MAINNET_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_BTC_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_USDT_MAINNET_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_USDT_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_USDC_MAINNET_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_USDC_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_ETH_MAINNET_ASSET:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_ETH_USD_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_ETH_MAINNET_ASSET and chain_id == chains['celo_testnet']:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_TESTNET_ETH_USD_PRICE_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )    

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_USDC_MAINNET_ASSET and chain_id == chains['celo_testnet']:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_TESTNET_USDC_USD_PRICE_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )   

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_USDT_MAINNET_ASSET and chain_id == chains['celo_testnet']:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_TESTNET_USDT_USD_PRICE_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )     

                elif base_asset == AjiraPayStreamConsts.ORACLE_CELO_BTC_MAINNET_ASSET and chain_id == chains['celo_testnet']:
                    oracle_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CHAINLINK_CELO_TESTNET_BTC_USD_PRICE_FEED_ADDRESS,
                        abi=cUSD_USD_celo_mainnet_price_feed_abi
                    )      
                    #return oracle_contract
                else:
                    oracle_contract = None
                #     #return oracle_contract
                # elif chain_id == chains['celo_mainnet']:
                #     oracle_contract = web3_service.eth.contract(
                #         address=AjiraPayStreamConsts.CHAINLINK_CELO_MAINNET_cUSD_USD_FEED_ADDRESS,
                #         abi=chainlink_eth_mainnet_usdt_usd_price_feed_abi #abi not verified
                #     )
                # else:
                #     oracle_contract = None
                return oracle_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())#use discord instead

    @staticmethod
    def get_payment_escrow_contract_by_chain(chain_id):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain_id)
            if web3_service is not None:
                escrow_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.CELO_MAINNET_PAYMENTS_ESCROW_CONTRACT_ADDRESS,
                        abi=celo_on_and_off_ramps_payment_escrow_contract_abi
                )
                
                return escrow_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())#use discord instead    

    @staticmethod
    def get_cusd_contract_by_chain(chain_id):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain_id)
            if web3_service is not None:
                cusd_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.cUSD_ASSET_ADDRESS_ON_CELO_MAINNET,
                        abi=cUSD_contract_abi_on_celo_mainnet
                )
                
                return cusd_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_payments_error_message_to_slack('@everyone ' + traceback.format_exc())#use discord instead

    @staticmethod
    def execute_asset_purchase(chain_id, asset_address, user_address, amount):
        decimals = 0
        asset_symbol = None
        asset_name = None
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain_id)
            if web3_service is None:
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': "Error! could not fetch web3",
                    "data": None
                })
            
            escrow_contract = Web3Service.get_payment_escrow_contract_by_chain(chain_id=int(chain_id))
            if escrow_contract is None:
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': "Error! could not fetch escrow contract",
                    "data": None
                })
            
            #acct = web3_service.eth.account.from_key(AjiraPayStreamConsts.ESCROW_ADMIN_ACCOUNT_INFO['private_key'])
            #web3_service.middleware_onion.add(construct_sign_and_send_raw_middleware(acct))
            #web3_service.eth.default_account = acct.address

            #build transaction
            purchase_tx = escrow_contract.functions.executeERC20Payment(
                web3_service.to_checksum_address(asset_address),
                web3_service.to_checksum_address(user_address),
                #amount
                web3_service.to_wei(amount, 'ether')
                #float(amount)
            ).build_transaction({
                'from': AjiraPayStreamConsts.ESCROW_ADMIN_ACCOUNT_INFO['address'],
                'nonce': web3_service.to_hex(
                    web3_service.eth.get_transaction_count(
                        web3_service.to_checksum_address(AjiraPayStreamConsts.ESCROW_ADMIN_ACCOUNT_INFO['address'])
                ))
            })

            #tx_create = web3_service.eth.send_transaction(purchase_tx)

            #sign transactions
            tx_create = web3_service.eth.account.sign_transaction(purchase_tx, AjiraPayStreamConsts.ESCROW_ADMIN_ACCOUNT_INFO['private_key'])
    
            #Send tx and wait for receipt after execution
            tx_hash = web3_service.eth.send_raw_transaction(tx_create.rawTransaction)
            tx_receipt = web3_service.eth.wait_for_transaction_receipt(tx_hash)
            #print(f'Tx successful with hash: { tx_receipt.transactionHash.hex() }')
            
            token_info = Web3Service.get_token_info(
                chain=int(chain_id), 
                token_address=web3_service.to_checksum_address(asset_address)
            )

            if token_info is not None:
                decimals = token_info['decimals']
                if decimals is not None:
                    _amount = float(amount) #float(float(amount) / ( 10 * 10 ** decimals)) #if decimals is not None else float(amount)
                else:
                    _amount = float(amount)
                asset_symbol = token_info['symbol']
                asset_name = token_info['name']

            return jsonify({
                'status': True,
                'status_code': 200,
                'message': "Success",
                'data': {
                    'asset_symbol': asset_symbol,
                    'asset_name': asset_name,
                    'amount': _amount,
                    'asset_decimals': decimals,
                    'tx_hash': tx_receipt.transactionHash.hex()
                    },
                })
        
        except:
            traceback.print_exc()
            logger_service.send_payments_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'status': False,
                'status_code': 500,
                'message': "Error! Something went wrong completing purchase",
                "data": None
        })

    @staticmethod
    def send_crypto_payment(chain_id, from_address, to_address, amount):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain_id)
            
            if web3_service is None:
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': "Error! could not fetch web3 instance",
                    "data": None
                })
            
            recipient = web3_service.to_checksum_address(to_address)
            initiator_address = web3_service.to_checksum_address(from_address)

            cusd_contract = Web3Service.get_cusd_contract_by_chain(chain_id=int(chain_id))
            
            if cusd_contract is None:
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': "Error! could not fetch contract",
                    "data": None
            })

            try:
                send_cusd_tx = cusd_contract.functions.transfer(
                    recipient,
                    web3_service.to_wei(amount, 'ether')
                ).transact({'from': initiator_address})

                #tx_receipt = web3_service.eth.wait_for_transaction_receipt(send_cusd_tx)
                _tx_receipt = web3_service.eth.get_transaction_receipt(send_cusd_tx)

                print(_tx_receipt.transactionHash.hex())

                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': _tx_receipt.transactionHash.hex()
                })
            except:
                logger_service.send_payments_error_message_to_slack('@everyone ' + traceback.format_exc())
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Could not process send cUSD transaction ',
                    'data': None
                })

        except:
            logger_service.send_payments_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'status': False,
                'status_code': 500,
                'message': "Error! Something went wrong initiating cUSD send transaction",
                "data": None
        })

    @staticmethod
    def get_ajp_linea_presale_contract():
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=AjiraPayStreamConsts.LINEA_MAINNET_CHAIN_ID)
            if web3_service is not None:
                linea_presale_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.AJP_PRESALE_LINEA_V3_CONTRACT_ADDRESS,
                        abi=v3_presale_contract_abi
                )
                
                return linea_presale_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())#use discord instead  

    @staticmethod
    def get_ajp_linea_token_contract():
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=AjiraPayStreamConsts.LINEA_MAINNET_CHAIN_ID)
            if web3_service is not None:
                ajp_token_contract = web3_service.eth.contract(
                        address=AjiraPayStreamConsts.AJIRA_PAY_LINEA_TOKEN_CONTRACT_ADDRESS,
                        abi=ajirapay_token_abi
                )
                
                return ajp_token_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())#use discord instead  