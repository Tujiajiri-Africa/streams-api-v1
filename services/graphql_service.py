from py_singleton import singleton
from utils.consts import AjiraPayStreamConsts
from services.logger_service import LoggerService
import traceback

logger_service = LoggerService

@singleton
class GraphQLService(object):
    @staticmethod
    def get_endpoint_by_chain(chain_id):
        try:
            if chain_id == AjiraPayStreamConsts.LINEA_TESTNET_CHAIN_ID:
                return AjiraPayStreamConsts.LINEA_GOERLI_SUBGRAPH_ENDPOINT
            elif chain_id == AjiraPayStreamConsts.LINEA_MAINNET_CHAIN_ID:
                return AjiraPayStreamConsts.LINEA_MAINNET_SUBGRAPH_ENDPOINT
            elif chain_id == AjiraPayStreamConsts.POLYGON_MAINNET_CHAIN_ID:
                return AjiraPayStreamConsts.POLYGON_MATIC_MAINNET_SUBGRAPH_ENDPOINT
            elif chain_id == AjiraPayStreamConsts.ARBITRUM_ONE_MAINNET_CHAIN_ID:
                return AjiraPayStreamConsts.ARBITRUM_ONE_MAINNET_SUBGRAPH_ENDPOINT
            elif chain_id == AjiraPayStreamConsts.BSC_MAINNET_CHAIN_ID:
                return AjiraPayStreamConsts.BSC_MAINNET_SUBGRAPH_ENDPOINT
            elif chain_id == AjiraPayStreamConsts.CELO_MAINNET_CHAIN_ID:
                return AjiraPayStreamConsts.CELO_MAINNET_SUBGRAPH_ENDPOINT
            else:
                return None
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
