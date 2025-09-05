from py_singleton import singleton

from services.logger_service import LoggerService
from services.web3_service import Web3Service

from utils.consts import AjiraPayStreamConsts
from flask import jsonify

import traceback

logger_service = LoggerService()
web3_service = Web3Service()

@singleton
class AjiraPayPresaleService(object):
    @staticmethod
    def get_presale_phase_details(phase_id):
        if int(phase_id) not in AjiraPayStreamConsts.VALID_PRESALE_PHASES:
            return jsonify({
                'message': 'Invalid presale phase',
                'status': False,
                'status_code': 400,
                'data': None
            })
        try:
            token_decimals = 18

            presale_contract = web3_service.get_ajp_linea_presale_contract()
            
            if presale_contract is not None:
                presale_phase = presale_contract.functions.getPhaseInfo(phase_id).call()
                price = presale_phase[0] / (10 ** token_decimals) 
                allocation = presale_phase[1] / (10 ** token_decimals)
                total_tokens_sold = presale_phase[2] / (10 ** token_decimals) if int(presale_phase[2]) > 0 else 0
                bonus_percentage = presale_phase[3] / 100
                duration = presale_phase[4]
                start_time = presale_phase[5]
                is_active = presale_phase[6]

                percentage_sold = (int(total_tokens_sold) / int(allocation)) * 100 if int(total_tokens_sold) > 0 else 0
                
                presale_data = {
                    "price": price,
                    "allocation": allocation,
                    "totalTokensSold": total_tokens_sold,
                    "percentageBonus": bonus_percentage,
                    "totalDuration": duration,
                    "startTime": start_time,
                    "isActive": is_active,
                    "progress": percentage_sold
                }
            
                return jsonify({
                    'message': 'Success',
                    'status': True,
                    'status_code': 200,
                    'data': presale_data
                })
            else:
                return jsonify({
                    'message': 'Presale contract configuration error',
                    'status': False,
                    'status_code': 400,
                    'data': None
                })
        except Exception as e:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'message': "Internal server error on fetching presale phase info",
                'status': False,
                'status_code': 500,
                'data': None
            })