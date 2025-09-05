from py_singleton import singleton
import requests
from requests.auth import HTTPBasicAuth
from flask import jsonify
import base64
from datetime import datetime
import json
import os
from services.logger_service import LoggerService
import traceback

#https://medium.com/@kabakiantony/integrating-mpesa-express-stk-push-to-your-python-app-7831c59800fd
#https://github.com/stangatimu/safaricom-daraja-api-stk-push-python/blob/master/app.py

from dotenv import load_dotenv

load_dotenv()

logger_service = LoggerService()

class MpesaC2bCredential:
    consumer_key = os.environ.get('MPESA_CONSUMER_KEY')
    consumer_secret = os.environ.get('MPESA_CONSUMER_SECRET')
    business_short_code = os.environ.get('MPESA_BUSINESS_SHORT_CODE')
    pass_key = os.environ.get('MPESA_PASS_KEY')
    c2b_party_a = "600996"
    b2c_party_a = "600996"
    c2b_initiator_name = 'testapi'
    b2c_initiator_name = "testapi"

class MpesaApiUrl:
    stk_push_api_URL = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    authentication_api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    stk_query_url = 'https://sandbox.safaricom.co.ke/mpesa/stkpushquery/v1/query'
    b2c_sandbox_api_url = "https://sandbox.safaricom.co.ke/mpesa/b2c/v3/paymentrequest"
    c2b_timeout_url = ""
    c2b_result_url = ''
    b2c_timeout_url = ''
    b2c_result_url = ''

class MpesaAccessToken:
    @staticmethod
    def get_access_token():
        """Get M-Pesa access token with proper error handling"""
        try:
            response = requests.get(
                MpesaApiUrl.authentication_api_URL,
                auth=HTTPBasicAuth(MpesaC2bCredential.consumer_key, MpesaC2bCredential.consumer_secret),
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"M-Pesa API authentication failed: {response.status_code} - {response.text}")
                return None
            
            if not response.text.strip():
                print("Empty response from M-Pesa authentication API")
                return None
                
            mpesa_access_token = json.loads(response.text)
            
            if 'access_token' not in mpesa_access_token:
                print(f"No access_token in M-Pesa response: {mpesa_access_token}")
                return None
                
            return mpesa_access_token['access_token']
            
        except requests.exceptions.RequestException as e:
            print(f"M-Pesa API request error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"M-Pesa API JSON decode error: {e}")
            print(f"Response text: {response.text}")
            return None
        except Exception as e:
            print(f"Unexpected error getting M-Pesa token: {e}")
            return None

class LipaNaMpesaPassword:
    @staticmethod
    def generate_password():
        """Generate password with current timestamp"""
        lipa_time = datetime.now().strftime('%Y%m%d%H%M%S')
        Business_short_code = MpesaC2bCredential.business_short_code
        passkey = MpesaC2bCredential.pass_key

        data_to_encode = Business_short_code + passkey + lipa_time
        online_password = base64.b64encode(data_to_encode.encode())
        decode_password = online_password.decode('utf-8')
        
        return {
            'password': decode_password,
            'timestamp': lipa_time,
            'business_short_code': Business_short_code
        }

# FIXED: Improved error handling
def generate_access_token():
    """Legacy function - use MpesaAccessToken.get_access_token() instead"""
    try:
        r = requests.get(
            MpesaApiUrl.authentication_api_URL, 
            auth=HTTPBasicAuth(
                MpesaC2bCredential.consumer_key, 
                MpesaC2bCredential.consumer_secret
            ),
            timeout=30
        )
        
        if r.status_code != 200:
            print(f"Authentication failed: {r.status_code} - {r.text}")
            return None
            
        if not r.text.strip():
            print("Empty response from authentication API")
            return None
            
        mpesa_access_token = json.loads(r.text)
        
        if 'access_token' not in mpesa_access_token:
            print(f"No access_token in response: {mpesa_access_token}")
            return None
            
        return mpesa_access_token['access_token']
        
    except Exception as e:
        print(f"Error generating access token: {e}")
        return None

@singleton
class MpesaService(object):
    @staticmethod
    def get_access_token(consumer_key, consumer_secret):
        try:
            api_url = MpesaApiUrl.authentication_api_URL
            res = requests.get(api_url, auth=HTTPBasicAuth(consumer_key, consumer_secret), timeout=30)
            
            if res.status_code != 200:
                return jsonify({
                    'status': False,
                    'status_code': res.status_code,
                    'message': f'Authentication failed: {res.text}',
                    'data': None
                })
            
            response_data = json.loads(res.text)
            
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
                'data': response_data.get('access_token')
            })
            
        except Exception as e:
            return jsonify({
                'status': False,
                'status_code': 500,
                'message': f'Error getting access token: {str(e)}',
                'data': None
            })
    
    @staticmethod
    def initiate_stk_push(amount, call_back_url, partyA):
        try:
            access_token = generate_access_token()
            if not access_token:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to get access token',
                    'data': None
                })
                
            api_url = MpesaApiUrl.stk_push_api_URL
            headers = {"Authorization": "Bearer %s" % access_token}

            # Use the improved password generation
            password_data = LipaNaMpesaPassword.generate_password()

            request = {
                "BusinessShortCode": password_data['business_short_code'],
                "Password": password_data['password'],
                "Timestamp": password_data['timestamp'],
                "TransactionType": "CustomerPayBillOnline",
                "Amount": amount,
                "PartyA": partyA,
                "PartyB": password_data['business_short_code'],
                "PhoneNumber": partyA,
                "CallBackURL": call_back_url,
                "AccountReference": "AjiraPay",
                "TransactionDesc": "Payment test"
            }

            response = requests.post(api_url, json=request, headers=headers, timeout=30)
            print(response.text)

            if not response.text.strip():
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Empty response from STK Push API',
                    'data': None
                })

            response_data = json.loads(response.text)

            if response.status_code == 200:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'MerchantRequestID': response_data.get('MerchantRequestID'),
                        'CheckoutRequestID': response_data.get('CheckoutRequestID'),
                        'ResponseCode': response_data.get('ResponseCode'),
                        'ResponseDescription': response_data.get('ResponseDescription'),
                        'CustomerMessage': response_data.get('CustomerMessage'),
                        'Timestamp': password_data['timestamp'],
                        'BusinessShortCode': password_data['business_short_code'],
                        'Password': password_data['password']
                    }
                })
            else:
                return jsonify({
                    'status': False,
                    'status_code': response.status_code,
                    'message': f'STK Push failed: {response_data}',
                    'data': response_data
                })
                
        except json.JSONDecodeError as e:
            return jsonify({
                'status': False,
                'message': f'JSON decode error in STK Push: {str(e)}',
                'status_code': 500,
                'data': None
            })
        except Exception as e:
            return jsonify({
                'status': False,
                'message': f'Error initiating STK Push: {str(e)}',
                'status_code': 500,
                'data': None
            })

    @staticmethod
    def process_stk_query(password, timestamp, checkout_request_id):
        try:
            access_token = generate_access_token()
            if not access_token:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to get access token',
                    'data': None
                })
                
            api_url = MpesaApiUrl.stk_query_url
            headers = {"Authorization": "Bearer %s" % access_token}
            BusinessShortCode = MpesaC2bCredential.business_short_code
                        
            request = {
                'BusinessShortCode': BusinessShortCode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }

            response = requests.post(api_url, json=request, headers=headers, timeout=30)
            print(response.text)

            if not response.text.strip():
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Empty response from STK Query API',
                    'data': None
                })

            response_data = json.loads(response.text)

            if response.status_code == 200:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'ResponseCode': response_data.get('ResponseCode'),
                        'ResultCode': response_data.get('ResultCode'),
                        'ResponseDescription': response_data.get('ResponseDescription'),
                        'ResultDesc': response_data.get('ResultDesc')
                    }
                })
            else:
                return jsonify({
                    'status': False,
                    'status_code': response.status_code,
                    'message': f'STK Query failed: {response_data}',
                    'data': response_data
                })
                
        except json.JSONDecodeError as e:
            return jsonify({
                'status': False,
                'message': f'JSON decode error in STK Query: {str(e)}',
                'status_code': 500,
                'data': None
            })
        except Exception as e:
            return jsonify({
                'status': False,
                'message': f'Error querying STK Push: {str(e)}',
                'status_code': 500,
                'data': None
            })
    
    @staticmethod
    def process_b2c_account_withdrawal(
        security_credential, 
        recipient_phone, 
        amount, 
        originator_conversation_id, 
        callback_url, 
        queue_timeout_url, 
        command_id, 
        remarks,
        occasion
    ):
        try:
            PartyA = MpesaC2bCredential.b2c_party_a
            InitiatorName = MpesaC2bCredential.b2c_initiator_name
            
            access_token = generate_access_token()
            if not access_token:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to get access token',
                    'data': None
                })
                
            api_url = MpesaApiUrl.b2c_sandbox_api_url
            headers = {"Authorization": "Bearer %s" % access_token}

            payload = {
                "OriginatorConversationID": originator_conversation_id,
                "InitiatorName": InitiatorName,
                "SecurityCredential": security_credential,
                "CommandID": command_id,
                "Amount": amount,
                "PartyA": PartyA,
                "PartyB": recipient_phone,
                "Remarks": remarks,
                "QueueTimeOutURL": queue_timeout_url,
                "ResultURL": callback_url,
                "Occassion": occasion
            }

            response = requests.post(api_url, json=payload, headers=headers, timeout=30)
            print(response.text)

            if not response.text.strip():
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Empty response from B2C API',
                    'data': None
                })

            response_data = json.loads(response.text)

            if response.status_code == 200:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'ConversationID': response_data.get('ConversationID'),
                        'OriginatorConversationID': response_data.get('OriginatorConversationID'),
                        'ResponseCode': response_data.get('ResponseCode'),
                        'ResponseDescription': response_data.get('ResponseDescription')
                    }
                })
            else:   
                data = {
                    'requestId': response_data.get('requestId'),
                    'OriginatorConversationID': response_data.get('OriginatorConversationID'),
                    'errorMessage': response_data.get('errorMessage'),
                    'errorCode': response_data.get('errorCode')
                }       

                print(data)      
                logger_service.send_payments_error_message_to_slack('@everyone '+ str(data))

                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Failed to process withdrawal',
                    'data': data
                })

        except json.JSONDecodeError as e:
            logger_service.send_payments_error_message_to_slack('@everyone JSON decode error in B2C withdrawal: '+ str(e))
            return jsonify({
                'status': False,
                'message': f'JSON decode error in B2C withdrawal: {str(e)}',
                'status_code': 500,
                'data': None
            })
        except Exception as e:
            logger_service.send_payments_error_message_to_slack('@everyone Error in B2C withdrawal: '+ str(e))
            return jsonify({
                'status': False,
                'message': f'Error processing withdrawal: {str(e)}',
                'status_code': 500,
                'data': None
            })

    @staticmethod
    def process_b2c_send_money_payment(
        security_credential, 
        recipient_phone, 
        amount, 
        originator_conversation_id, 
        callback_url, 
        queue_timeout_url, 
        command_id, 
        remarks,
        occasion
    ):
        try:
            PartyA = MpesaC2bCredential.b2c_party_a
            InitiatorName = MpesaC2bCredential.b2c_initiator_name
            
            access_token = generate_access_token()
            if not access_token:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to get access token',
                    'data': None
                })
                
            api_url = MpesaApiUrl.b2c_sandbox_api_url
            headers = {"Authorization": "Bearer %s" % access_token}

            payload = {
                "OriginatorConversationID": originator_conversation_id,
                "InitiatorName": InitiatorName,
                "SecurityCredential": security_credential,
                "CommandID": command_id,
                "Amount": amount,
                "PartyA": PartyA,
                "PartyB": recipient_phone,
                "Remarks": remarks,
                "QueueTimeOutURL": queue_timeout_url,
                "ResultURL": callback_url,
                "Occassion": occasion
            }

            response = requests.post(api_url, json=payload, headers=headers, timeout=30)
            print(response.text)

            if not response.text.strip():
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Empty response from B2C API',
                    'data': None
                })

            response_data = json.loads(response.text)

            if response.status_code == 200:
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'ConversationID': response_data.get('ConversationID'),
                        'OriginatorConversationID': response_data.get('OriginatorConversationID'),
                        'ResponseCode': response_data.get('ResponseCode'),
                        'ResponseDescription': response_data.get('ResponseDescription')
                    }
                })
            else:   
                data = {
                    'requestId': response_data.get('requestId'),
                    'OriginatorConversationID': response_data.get('OriginatorConversationID'),
                    'errorMessage': response_data.get('errorMessage'),
                    'errorCode': response_data.get('errorCode')
                }       

                print(data)      
                logger_service.send_payments_error_message_to_slack('@everyone B2C payment error: '+ response_data.get('errorMessage', 'Unknown error'))

                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Failed to process M-Pesa payment',
                    'data': data
                })

        except json.JSONDecodeError as e:
            logger_service.send_payments_error_message_to_slack('@everyone JSON decode error in B2C payment: '+ str(e))
            return jsonify({
                'status': False,
                'message': f'JSON decode error in B2C payment: {str(e)}',
                'status_code': 500,
                'data': None
            })
        except Exception as e:
            logger_service.send_payments_error_message_to_slack('@everyone Error in B2C payment: '+ str(e))
            return jsonify({
                'status': False,
                'message': f'Error processing M-Pesa payment: {str(e)}',
                'status_code': 500,
                'data': None
            })
        
    @staticmethod
    def process_stk_callback(request):
        try:
            stk_callback_response = json.loads(request.body)
            log_file = "Mpesastkresponse.json"
            
            with open(log_file, "a") as log:
                json.dump(stk_callback_response, log)
            
            callback_data = stk_callback_response['Body']['stkCallback']
            merchant_request_id = callback_data['MerchantRequestID']
            checkout_request_id = callback_data['CheckoutRequestID']
            result_code = callback_data['ResultCode']
            result_desc = callback_data['ResultDesc']
            
            headers = {"Accept": "application/json", 'Content-Type': 'application/json'}
            endpoint = "https://api.ajirapay.finance/api/v1/payments/deposits/stk-callback-api"
            
            # Handle successful callback
            if result_code == 0:
                metadata_items = callback_data['CallbackMetadata']['Item']
                amount = metadata_items[0]['Value']
                transaction_id = metadata_items[1]['Value']
                transaction_date = metadata_items[3]['Value']
                user_phone_number = metadata_items[4]['Value']
                
                data = {
                    'data': {
                        'MerchantRequestID': merchant_request_id,
                        'CheckoutRequestID': checkout_request_id,
                        'ResultCode': result_code,
                        'ResultDesc': result_desc,
                        'Amount': amount,
                        'MpesaReceiptNumber': transaction_id,
                        'TransactionDate': transaction_date,
                        'PhoneNumber': user_phone_number
                    }
                }
                
                requests.post(endpoint, json=data, headers=headers, timeout=30)
                
                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': data['data']
                })
            
            # Handle failed callback (1032 or other error codes)
            elif result_code == 1032:
                data = {
                    'data': {
                        'MerchantRequestID': merchant_request_id,
                        'CheckoutRequestID': checkout_request_id,
                        'ResultCode': result_code,
                        'ResultDesc': result_desc,
                        'Amount': None,
                        'MpesaReceiptNumber': None,
                        'TransactionDate': None,
                        'PhoneNumber': None
                    }
                }

                requests.post(endpoint, json=data, headers=headers, timeout=30)
                            
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Deposit transaction failed',
                    'data': data['data']
                })
            
            # Handle other error codes
            else:
                data = {
                    'data': {
                        'MerchantRequestID': merchant_request_id,
                        'CheckoutRequestID': checkout_request_id,
                        'ResultCode': result_code,
                        'ResultDesc': result_desc,
                        'Amount': None,
                        'MpesaReceiptNumber': None,
                        'TransactionDate': None,
                        'PhoneNumber': None
                    }
                }

                requests.post(endpoint, json=data, headers=headers, timeout=30)
                            
                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': f'Transaction failed with code: {result_code}',
                    'data': data['data']
                })
                
        except json.JSONDecodeError as e:
            return jsonify({
                'status': False,
                'message': f'JSON decode error in callback: {str(e)}',
                'status_code': 500,
                'data': None
            })
        except Exception as e:
            return jsonify({
                'status': False,
                'message': f'Error processing STK callback: {str(e)}',
                'status_code': 500,
                'data': None
            })