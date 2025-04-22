import os
import pymysql.cursors
from py_singleton import singleton
from services.logger_service import LoggerService
import traceback
from dotenv import load_dotenv

load_dotenv()

logger_service = LoggerService()

DB_NAME = os.environ.get('DB_NAME')
DB_HOST =  os.environ.get('DB_HOST')
DB_USER = os.environ.get('MYSQL_USER')
DB_PWD = os.environ.get('DB_PWD')
DB_PORT = os.environ.get('DB_PORT')

@singleton
class DbService(object):
    @staticmethod
    def get_connection():
        try:
            connection = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PWD,
            database=DB_NAME,
            port=3306, #8886
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=15000
        )

            return connection
        except:
            traceback.print_exc()
            logger_service.send_error_message_to_slack('@everyone ' + traceback.format_exc())
    

