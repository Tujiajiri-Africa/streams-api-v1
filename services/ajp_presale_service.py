from py_singleton import singleton

from services.logger_service import LoggerService
from services.web3_service import Web3Service

from utils.consts import AjiraPayStreamConsts
from flask import jsonify

import traceback

logger_service = LoggerService()
web3_service = Web3Service()

def get_phase_name(phase_id):
    if phase_id not in AjiraPayStreamConsts.VALID_PRESALE_PHASES:
        return "unknown"
        
    if phase_id == 0:
        return "Public Phase Round 1"
    elif phase_id == 1:
        return "Public Phase Round 2"
    else:
        return "Final Public Round"

@singleton
class AjiraPayPresaleService(object):
    @staticmethod
    def get_presale_stats():
        presale_contract = web3_service.get_ajp_linea_presale_contract()
        if presale_contract is None:
            return jsonify({
                'message': 'Contract configuration error',
                'status': False,
                'status_code': 400,
                'data': None
            })

        decimals = 18
        usdc_decimals = 6
        usdt_decimals = 6

        try:
            total_usd_raised = presale_contract.functions.totalUSDRaised().call()
            total_eth_raised = presale_contract.functions.totalETHRaised().call()
            total_usdc_raised = presale_contract.functions.totalUSDCRaised().call()
            total_usdt_raised = presale_contract.functions.totalUSDTRaised().call()
            total_tokens_sold = presale_contract.functions.totalTokensSold().call()
            total_bonus_tokens = presale_contract.functions.totalBonusTokens().call()
            total_contributors = presale_contract.functions.totalContributors().call()

            current_active_phase = presale_contract.functions.currentPhase().call()

            current_phase_data = presale_contract.functions.getPhaseInfo(int(current_active_phase)).call()

            current_phase_price = current_phase_data[0] / (10 ** decimals) 
            current_phase_allocation = current_phase_data[1] / (10 ** decimals)
            current_phase_total_tokens_sold = current_phase_data[2] / (10 ** decimals) if int(current_phase_data[2]) > 0 else 0
            current_phase_bonus_percentage = current_phase_data[3] / 100
            current_phase_duration = current_phase_data[4]
            current_phase_start_time = current_phase_data[5]
            current_phase_is_active = current_phase_data[6]

            current_phase_percentage_sold = (int(current_phase_total_tokens_sold) / int(current_phase_allocation)) * 100 if int(current_phase_total_tokens_sold) > 0 else 0

            current_phase_data = {
                "price": current_phase_price,
                "allocation": current_phase_allocation,
                "totalTokensSold": current_phase_total_tokens_sold,
                "percentageBonus": current_phase_bonus_percentage,
                "totalDuration": current_phase_duration,
                "startTime": current_phase_start_time,
                "isActive": current_phase_is_active,
                "progress": current_phase_percentage_sold
            }

            stats = {
                "totalUsdRaised" : float(total_usd_raised) / (10 ** decimals) if float(total_usd_raised) > 0  else 0,
                "totalEthRaised": float(total_eth_raised) / (10 ** decimals) if float(total_eth_raised) > 0 else 0,
                "totalUsdcRaised": float(total_usdc_raised) / (10 ** usdc_decimals) if float(usdc_decimals) > 0 else 0,
                "totalUsdtRaised": float(total_usdt_raised) / (10 ** usdt_decimals) if float(total_usdt_raised) > 0 else 0,
                "totalTokensSold": float(total_tokens_sold) / (10 ** decimals) if float(total_tokens_sold) > 0 else 0,
                "totalBonusTokens": float(total_bonus_tokens) / (10 ** decimals) if float(total_bonus_tokens) > 0 else 0,
                "totalContributors": int(total_contributors),
                "currentPhaseId": float(current_active_phase),
                "currentPhaseInfo": current_phase_data
            }
            
            return jsonify({
                "status": True,
                "message": "Success",
                "status_code": 200,
                'data': stats
            })
        
        except Exception as e:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'message': "Internal server error on fetching presale phase stats",
                'status': False,
                'status_code': 500,
                'data': None
            })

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
                usd_raised = presale_phase[6] / ( 10 ** token_decimals) if float(presale_phase[6]) > 0 else 0
                total_contributors = presale_phase[7]
                is_active = presale_phase[8]

                percentage_sold = (int(total_tokens_sold) / int(allocation)) * 100 if int(total_tokens_sold) > 0 else 0
                
                presale_data = {
                    "price": price,
                    "allocation": allocation,
                    "totalTokensSold": total_tokens_sold,
                    "percentageBonus": bonus_percentage,
                    "totalDuration": duration,
                    "startTime": start_time,
                    "isActive": is_active,
                    "progress": percentage_sold,
                    "totalContributors": total_contributors,
                    "totalUSDRaised": usd_raised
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

    @staticmethod
    def get_buyer_position(address: str):
        if not address or address is None:
            return jsonify({
                'message': 'Invalid user wallet address',
                'status': False,
                'status_code': 400,
                'data': None
            })
        
        decimals = 18
        usdc_decimals = 6
        usdt_decimals = 6 

        try:
            presale_contract = web3_service.get_ajp_linea_presale_contract()
            if presale_contract is None:
                return jsonify({
                    'message': 'Presale contract not configured',
                    'status': False,
                    'status_code': 400,
                    'data': None
                })

            user_position = presale_contract.functions.getUserInfo(address).call()

            if user_position is None:
                return jsonify({
                    'message': 'User position not found',
                    'status': False,
                    'status_code': 400,
                    'data': None
                })

            total_usd_contributed = user_position[0]
            total_eth_contributed = user_position[1]
            total_usdc_contributed = user_position[2]
            total_usdt_contributed = user_position[3]
            total_tokens_bought = user_position[4]
            total_token_bonuses = user_position[5]
            total_claimed_tokens = user_position[6]
            is_whitelisted = user_position[7]

            buyer_position_data = {
                "totalUsdContributed": float(total_usd_contributed) / (10 ** decimals) if float(total_usd_contributed) > 0 else 0,
                "totalEthContributed": float(total_eth_contributed) / (10 ** decimals) if float(total_eth_contributed) > 0 else 0,
                "totalUsdcContributed": float(total_usdc_contributed) / (10 ** usdc_decimals) if float(total_usdc_contributed) > 0 else 0,
                "totalUsdtContributed": float(total_usdt_contributed) / (10 ** usdt_decimals) if float(total_usdt_contributed) > 0 else 0,
                "totalTokensBought": float(total_tokens_bought) / (10 ** decimals) if float(total_tokens_bought) > 0 else 0,
                "totalTokenBonuses": float(total_token_bonuses) / (10 ** decimals) if float(total_token_bonuses) > 0 else 0,
                "totalTokensClaimed": float(total_claimed_tokens) / (10 ** decimals) if float(total_claimed_tokens) > 0 else 0,
                "isWhitelisted": is_whitelisted
            }

            return jsonify({
                "status": True,
                "status_code": 200,
                "message": "Success",
                "data": buyer_position_data
            })
        except Exception as e:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'message': "Internal server error on fetching buyer position",
                'status': False,
                'status_code': 500,
                'data': None
            })

    @staticmethod
    def get_presale_phases():
        """
        Fetches presale phase data from smart contract and returns sorted by active phase and duration.
        """
        presale_phases = AjiraPayStreamConsts.VALID_PRESALE_PHASES  # [0,1,2]
        token_decimals = 18
        token_divisor = 10 ** token_decimals 

        try:
            presale_contract = web3_service.get_ajp_linea_presale_contract()

            if presale_contract is None:
                return jsonify({
                    'message': 'Presale contract not configured',
                    'status': False,
                    'status_code': 400,
                    'data': None
                })

            phase_data = []
            
            for phase_id in presale_phases:
                try:
                    
                    presale_phase = presale_contract.functions.getPhaseInfo(phase_id).call()
                    
                    price = presale_phase[0] / token_divisor 
                    allocation = presale_phase[1] / token_divisor
                    total_tokens_sold_raw = presale_phase[2]
                    total_tokens_sold = total_tokens_sold_raw / token_divisor if total_tokens_sold_raw > 0 else 0

                    bonus_percentage = presale_phase[3] / 100
                    duration = presale_phase[4]
                    start_time = presale_phase[5]
                    usd_raised = presale_phase[6] / token_divisor if float(presale_phase[6]) > 0 else 0
                    total_contributors = presale_phase[7]
                    is_active = presale_phase[8]

                    progress = (total_tokens_sold / allocation * 100) if total_tokens_sold > 0 and allocation > 0 else 0
                    
                    presale_data = {
                        "phaseId": phase_id, 
                        "price": price,
                        "allocation": allocation,
                        "totalTokensSold": total_tokens_sold,
                        "percentageBonus": bonus_percentage,
                        "totalDuration": duration,
                        "startTime": start_time,
                        "isActive": is_active,
                        "progress": progress,
                        "name": get_phase_name(phase_id=phase_id),
                        "totalContributors": total_contributors,
                        "totalUSDRaised": usd_raised
                    }

                    phase_data.append(presale_data)
                    
                except Exception as phase_error:
                    # Log individual phase errors but continue processing other phases
                    logger_service.send_error_message_to_slack(
                        f"Error processing phase {phase_id}: {str(phase_error)}"
                    )
                    continue
            
            # Sort phases: active phases first, then by duration (ascending)
            phase_data.sort(key=lambda x: (not x["isActive"], x["totalDuration"]))
            
            return jsonify({
                "status": True,
                "status_code": 200,
                "message": "Success",
                "data": phase_data
            })
            
        except Exception as e:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return jsonify({
                'message': "Internal server error on fetching presale phases",
                'status': False,
                'status_code': 500,
                'data': None
            })

    @staticmethod
    def get_current_presale_phase():
        try:
            token_decimals = 18

            presale_contract = web3_service.get_ajp_linea_presale_contract()
            
            if presale_contract is not None:
                presale_phase = presale_contract.functions.getCurrentPhaseInfo().call()
                phase_id = presale_phase[0]
                price = presale_phase[1] / (10 ** token_decimals) 
                allocation = presale_phase[2] / (10 ** token_decimals)
                total_tokens_sold = presale_phase[3] / (10 ** token_decimals) if int(presale_phase[3]) > 0 else 0
                bonus_percentage = presale_phase[4] / 100
                end_time = presale_phase[5]
                usd_raised = presale_phase[6] / ( 10 ** token_decimals) if float(presale_phase[6]) > 0 else 0
                total_contributors = presale_phase[7]
                is_active = presale_phase[8]

                percentage_sold = (int(total_tokens_sold) / int(allocation)) * 100 if int(total_tokens_sold) > 0 else 0
                
                presale_data = {
                    "phaseId": phase_id,
                    "price": price,
                    "allocation": allocation,
                    "totalTokensSold": total_tokens_sold,
                    "percentageBonus": bonus_percentage,
                    "isActive": is_active,
                    "progress": percentage_sold,
                    "totalContributors": total_contributors,
                    "totalUSDRaised": usd_raised,
                    "name": get_phase_name(phase_id=phase_id),
                    "endTime": end_time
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
                'message': "Internal server error on fetching current presale data",
                'status': False,
                'status_code': 500,
                'data': None
            })