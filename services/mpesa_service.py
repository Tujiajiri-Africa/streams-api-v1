from py_singleton import singleton
import requests
from requests.auth import HTTPBasicAuth
from flask import jsonify
import base64
from datetime import datetime
import json
import os

class MpesaC2bCredential:
    consumer_key = os.environ.get('MPESA_CONSUMER_KEY')
    consumer_secret = os.environ.get('MPESA_CONSUMER_SECRET')
    api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    business_short_code = os.environ.get('MPESA_BUSINESS_SHORT_CODE');
    pass_key = os.environ.get('MPESA_PASS_KEY')

class MpesaAccessToken:
    response = requests.get(MpesaC2bCredential.api_URL,
                     auth=HTTPBasicAuth(MpesaC2bCredential.consumer_key, MpesaC2bCredential.consumer_secret))
    mpesa_access_token = json.loads(response.text)
    validated_mpesa_access_token = mpesa_access_token['access_token']

class LipanaMpesaPpassword:
    lipa_time = datetime.now().strftime('%Y%m%d%H%M%S')
    Business_short_code = MpesaC2bCredential.business_short_code
    OffSetValue = '0'
    passkey = MpesaC2bCredential.pass_key

    data_to_encode = Business_short_code + passkey + lipa_time

    online_password = base64.b64encode(data_to_encode.encode())
    decode_password = online_password.decode('utf-8')

def getAccessToken():
    r = requests.get(MpesaC2bCredential.api_URL, 
                    auth=HTTPBasicAuth(
                            MpesaC2bCredential.consumer_key, 
                            MpesaC2bCredential.consumer_secret
                            )
                        )
    mpesa_access_token = json.loads(r.text)
    validated_mpesa_access_token = mpesa_access_token['access_token']

    return validated_mpesa_access_token

@singleton
class MpesaService(object):
    @staticmethod
    def get_access_token(consumer_key, consumer_secret):
        api_url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"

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
            access_token = getAccessToken()
            api_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
            headers = {"Authorization": "Bearer %s" % access_token}

            BusinessShortCode = LipanaMpesaPpassword.Business_short_code
            Password = LipanaMpesaPpassword.decode_password
            Timestamp = LipanaMpesaPpassword.lipa_time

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
                'message': 'Error: Something went wrong initiating mpesa deposit from API',
                'status_code': 500,
                'data': None
            }) 
