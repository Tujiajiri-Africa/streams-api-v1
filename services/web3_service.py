from py_singleton import singleton
from web3 import Web3
from utils.consts import AjiraPayStreamConsts

class Web3Service(object):
    def get_evm_kava_testnet_rpc()->str:
        return AjiraPayStreamConsts.kava_evm_testnet_rpc

    def get_evm_mainnet_rpc()->str:
        return AjiraPayStreamConsts.kava_evm_mainnet_rpc