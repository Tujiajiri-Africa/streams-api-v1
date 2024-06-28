from py_singleton import singleton
import requests
from requests.auth import HTTPBasicAuth
from flask import jsonify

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

