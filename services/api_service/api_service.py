from py_singleton import singleton
from services.logger_service import LoggerService
import requests
import traceback
import os
from dotenv import load_dotenv

load_dotenv()

logger_service = LoggerService()

api_key = os.environ.get('CMC_API_KEY')
base_url = os.environ.get('CMC_API_BASE_URL')

headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/json',
    'Accept-Encoding': 'utf-8',
    'X-CMC_PRO_API_KEY': "%s" %(api_key)
}

@singleton
class ApiService(object):
    @staticmethod
    def get_circulating_supply():
        brn_asset_slug = 'brn-metaverse'
        #listings_endpoint = base_url + 'listings/latest'
        quotes_endpoint = '%sv1/cryptocurrency/quotes/latest?slug=%s' %(base_url, brn_asset_slug) 
        try:
            response = requests.get(quotes_endpoint, headers=headers)
            data = response.json()
            id = data['data']['19519']['id']
            circulating_supply = data['data']['19519']['circulating_supply']
            total_supply = data['data']['19519']['total_supply']
            max_supply = data['data']['19519']['max_supply']
            name = data['data']['19519']['name']
            symbol = data['data']['19519']['symbol']
            price = data['data']['19519']['quote']['USD']['price']
            return round(circulating_supply)
        except:
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
            return None