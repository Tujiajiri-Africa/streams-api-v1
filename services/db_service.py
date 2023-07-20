import os
import pymysql.cursors

db_name = os.environ.get('DB_NAME')
db_host =  os.environ.get('DB_HOST')
db_user = os.environ.get('MYSQL_USER')
db_pwd = os.environ.get('DB_PWD')

connection = pymysql.connect(
    host=db_host,
    user=db_user,
    password=db_pwd,
    database=db_name,
    cursorclass=pymysql.cursors.DictCursor
)

