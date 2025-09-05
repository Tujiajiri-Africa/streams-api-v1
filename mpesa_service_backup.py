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
    response = requests.get(MpesaApiUrl.authentication_api_URL,
                     auth=HTTPBasicAuth(MpesaC2bCredential.consumer_key, MpesaC2bCredential.consumer_secret))
    mpesa_access_token = json.loads(response.text)
    validated_mpesa_access_token = mpesa_access_token['access_token']

class LipaNaMpesaPassword:
    lipa_time = datetime.now().strftime('%Y%m%d%H%M%S')
    Business_short_code = MpesaC2bCredential.business_short_code
    OffSetValue = '0'
    passkey = MpesaC2bCredential.pass_key

    data_to_encode = Business_short_code + passkey + lipa_time

    online_password = base64.b64encode(data_to_encode.encode())
    decode_password = online_password.decode('utf-8')

def generate_access_token():
    r = requests.get(MpesaApiUrl.authentication_api_URL, 
                    auth=HTTPBasicAuth(
                            MpesaC2bCredential.consumer_key, 
                            MpesaC2bCredential.consumer_secret
                            )
                        )
    mpesa_access_token = json.loads(r.text)
    validated_mpesa_access_token = mpesa_access_token['access_token']

    return validated_mpesa_access_token

@singleton
class MpesaServiceBackup(object):
    @staticmethod
    def get_access_token(consumer_key, consumer_secret):
        api_url = MpesaApiUrl.authentication_api_URL

        res = requests.get(api_url, auth=HTTPBasicAuth(consumer_key, consumer_secret))

        return jsonify({
            'status': True,
            'status_code': 200,
            'message': 'Success',
            'data': res.json()['access_token']
        })
    
    @staticmethod
    def initiate_stk_push(amount, call_back_url, partyA):
        try:
            access_token = generate_access_token()
            api_url = MpesaApiUrl.stk_push_api_URL
            headers = {"Authorization": "Bearer %s" % access_token}

            BusinessShortCode = LipaNaMpesaPassword.Business_short_code
            Password = LipaNaMpesaPassword.decode_password
            Timestamp = LipaNaMpesaPassword.lipa_time

            request = {
                "BusinessShortCode": BusinessShortCode,
                "Password": Password,
                "Timestamp": Timestamp,
                "TransactionType": "CustomerPayBillOnline",
                "Amount": amount,
                "PartyA": partyA,
                "PartyB": BusinessShortCode,
                "PhoneNumber": partyA,
                "CallBackURL": call_back_url,
                "AccountReference": "AjiraPay",
                "TransactionDesc": "Payment test"
            }

            response = requests.post(api_url, json=request, headers=headers)
            print(response.text)

            response_data = json.loads(response.text)

            if response.status_code == 200:
                merchant_request_id = response_data['MerchantRequestID']
                checkout_request_id = response_data['CheckoutRequestID']
                response_code = response_data['ResponseCode']
                response_description = response_data['ResponseDescription']
                customer_message = response_data['CustomerMessage']

                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'MerchantRequestID': merchant_request_id,
                        'CheckoutRequestID' : checkout_request_id,
                        'ResponseCode': response_code,
                        'ResponseDescription': response_description,
                        'CustomerMessage': customer_message,
                        'Timestamp': Timestamp,
                        'BusinessShortCode': BusinessShortCode,
                        'Password': Password
                    }
                })
            
            else:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to process request',
                    'data': None
                })
        except:
            return jsonify({
                'status': False,
                'message': 'Error: Something went wrong initiating mpesa deposit',
                'status_code': 500,
                'data': None
            }) 

    @staticmethod
    def process_stk_query(password, timestamp, checkout_request_id):
        try:
            access_token = generate_access_token()
            api_url = MpesaApiUrl.stk_query_url
            headers = {"Authorization": "Bearer %s" % access_token}

            BusinessShortCode = LipaNaMpesaPassword.Business_short_code
                        
            request = {
                'BusinessShortCode': BusinessShortCode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }

            response = requests.post(api_url, json=request, headers=headers)
            print(response.text)

            response_data = json.loads(response.text)

            if response.status_code == 200:
                result_code = response_data['ResultCode']
                response_code = response_data['ResponseCode']
                response_description = response_data['ResponseDescription']
                result_desc = response_data['ResultDesc']

                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        #'MerchantRequestID': merchant_request_id,
                        #'CheckoutRequestID' : checkout_request_id,
                        'ResponseCode': response_code,
                        'ResultCode': result_code,
                        'ResponseDescription': response_description,
                        'ResultDesc': result_desc
                        #'CustomerMessage': customer_message,
                        #'Timestamp': Timestamp,
                        #'BusinessShortCode': BusinessShortCode,
                        #'Password': Password
                    }
                })
            
            else:
                return jsonify({
                    'status': False,
                    'status_code': 500,
                    'message': 'Failed to process request',
                    'data': None
                })
        except:
            return jsonify({
                'status': False,
                'message': 'Error: Something went wrong querying mpesa stk push',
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

            response = requests.post(api_url, json=payload, headers=headers)
            print(response.text)

            response_data = json.loads(response.text)

            if response.status_code == 200:
                conversation_id = response_data['ConversationID']
                originator_conversation_id = response_data['OriginatorConversationID']
                response_code = response_data['ResponseCode']
                response_desc = response_data['ResponseDescription']

                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'ConversationID': conversation_id,
                        'OriginatorConversationID': originator_conversation_id,
                        'ResponseCode': response_code,
                        'ResponseDescription': response_desc
                    }
                })
            else:   
                data = {
                    'requestId': response_data['requestId'],
                    'OriginatorConversationID': response_data['OriginatorConversationID'],
                    'errorMessage': response_data['errorMessage'],
                    'errorCode': response_data['errorCode']
                }       

                print(data)      
                logger_service.send_payments_error_message_to_slack('@everyone '+ data)

                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Failed to process withdrawal',
                    'data': data
                })

        except:
            logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
            return jsonify({
                'status': False,
                'message': 'Error: Something went wrong processing withdrawal',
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

            response = requests.post(api_url, json=payload, headers=headers)
            print(response.text)

            response_data = json.loads(response.text)

            if response.status_code == 200:
                conversation_id = response_data['ConversationID']
                originator_conversation_id = response_data['OriginatorConversationID']
                response_code = response_data['ResponseCode']
                response_desc = response_data['ResponseDescription']

                return jsonify({
                    'status': True,
                    'status_code': 200,
                    'message': 'Success',
                    'data': {
                        'ConversationID': conversation_id,
                        'OriginatorConversationID': originator_conversation_id,
                        'ResponseCode': response_code,
                        'ResponseDescription': response_desc
                    }
                })
            else:   
                data = {
                    'requestId': response_data['requestId'],
                    'OriginatorConversationID': response_data['OriginatorConversationID'],
                    'errorMessage': response_data['errorMessage'],
                    'errorCode': response_data['errorCode']
                }       

                print(data)      
                logger_service.send_payments_error_message_to_slack('@everyone '+ response_data['errorMessage'])

                return jsonify({
                    'status': False,
                    'status_code': 400,
                    'message': 'Failed to process M-Pesa payment',
                    'data': data
                })

        except:
            logger_service.send_payments_error_message_to_slack('@everyone '+ traceback.format_exc())
            return jsonify({
                'status': False,
                'message': 'Error: Something went wrong processing M-Pesa payment',
                'status_code': 500,
                'data': None
            }) 
        
    @staticmethod
    def process_stk_callback(request):
        stk_callback_response = json.loads(request.body)
        log_file = "Mpesastkresponse.json"
        with open(log_file, "a") as log:
            json.dump(stk_callback_response, log)
        
        merchant_request_id = stk_callback_response['Body']['stkCallback']['MerchantRequestID']
        checkout_request_id = stk_callback_response['Body']['stkCallback']['CheckoutRequestID']
        result_code = stk_callback_response['Body']['stkCallback']['ResultCode']
        result_desc = stk_callback_response['Body']['stkCallback']['ResultDesc']
        amount = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][0]['Value']
        transaction_id = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][1]['Value']
        transaction_date = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][3]['Value']
        user_phone_number = stk_callback_response['Body']['stkCallback']['CallbackMetadata']['Item'][4]['Value']
    
        headers = {"Accept": "application/json", 'Content-Type': 'application/json'}
        endpoint = "https://api.ajirapay.finance/api/v1/payments/deposits/stk-callback-api"

        if result_code == 0:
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
            #print(data)
            
            requests.post(endpoint, json=data, headers=headers)
            
            return jsonify({
                'status': True,
                'status_code': 200,
                'message': 'Success',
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
            })
        
        if result_code == 1032:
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

            requests.post(endpoint, json=data, headers=headers)
                        
            return jsonify({
                'status': False,
                'status_code': 400,
                'message': 'Deposit transaction failed',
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
            })