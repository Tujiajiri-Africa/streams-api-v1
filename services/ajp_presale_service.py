from py_singleton import singleton

from web3 import Web3
from web3.middleware import construct_sign_and_send_raw_middleware, geth_poa_middleware
from utils.consts import AjiraPayStreamConsts

import traceback
from services.logger_service import LoggerService

from services.web3_service import Web3Service

logger_service = LoggerService()
web3_service = Web3Service()

@singleton
class AjiraPayPresaleService(object):
    pass