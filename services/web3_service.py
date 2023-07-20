from py_singleton import singleton
from web3 import Web3
from utils.consts import AjiraPayStreamConsts
from artifacts.abis.kava_stream_testnet import kava_testnet_stream_abi
from artifacts.abis.kava_stream_mainnet import kava_mainnet_stream_abi
import traceback
from services.logger_service import LoggerService

logger_service = LoggerService()

chains = {
    'mainnet': AjiraPayStreamConsts.KAVA_EVM_MAINNET_CHAIN_ID,
    'testnet': AjiraPayStreamConsts.KAVA_EVM_TESNET_CHAIN_ID
}

@singleton
class Web3Service(object):
    @staticmethod
    def get_kava_evm_rpc_by_chain(chain):
        try:
            if chain == chains['mainnet']:
                return AjiraPayStreamConsts.kava_evm_mainnet_rpc
            elif chain == chains['testnet']:
                return AjiraPayStreamConsts.kava_evm_tesnet_archive_websocket_archive
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

    @staticmethod
    def get_web3_service_by_chain(chain):
        rpc = Web3Service.get_kava_evm_rpc_by_chain(chain=chain)
        try:
            if rpc is not None:
                return Web3(Web3.WebsocketProvider(rpc))
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
        else:
            return None
        
    @staticmethod
    def get_stream_contract_by_chain(chain):
        try:
            web3_service = Web3Service.get_web3_service_by_chain(chain=chain)
            if web3_service is not None:
                if chain == chains['mainnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address = AjiraPayStreamConsts.kava_evm_mainnet_stream_contract_address,
                        abi=kava_mainnet_stream_abi)
                elif chain == chains['testnet']:
                    active_stream_contract = web3_service.eth.contract(
                        address = AjiraPayStreamConsts.kava_evm_testnet_stream_contract_address,
                        abi=kava_testnet_stream_abi)
                else:
                    active_stream_contract = None
                return active_stream_contract
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())

