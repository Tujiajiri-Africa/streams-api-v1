from py_singleton import singleton
import requests
import json
import traceback
import logging
from utils.consts import AjiraPayStreamConsts

logger = logging.getLogger('Ajira_Pay_Stream_Api_Service')
logger.setLevel(logging.DEBUG)

@singleton
class LoggerService(object):
    @staticmethod
    def send_error_message_to_slack(message):
        message = str(message)
        try:
            requests.post(url=AjiraPayStreamConsts.SLACK_WEBHOOK_URL, data=json.dumps({'text': message.replace('@everyone', '<!channel>') + ' '}),
                          headers={'Content-type': 'application/json'})
        except Exception as e:
            logger.error('Error sending message to slack \n ' + traceback.format_exc())

    @staticmethod
    def send_payments_error_message_to_slack(message):
        message = str(message)
        try:
            requests.post(url=AjiraPayStreamConsts.PAYMENTS_SLACK_WEBHOOK_URL, data=json.dumps({'text': message.replace('@everyone', '<!channel>') + ' '}),
                          headers={'Content-type': 'application/json'})
        except Exception as e:
            logger.error('Error sending message to slack  \n ' + traceback.format_exc())