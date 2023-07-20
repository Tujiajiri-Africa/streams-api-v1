import os
import pymysql.cursors

db_name = os.environ('DB_NAME')
db_host =  os.environ('DB_HOST')
db_user = os.environ('MYSQL_USER')
db_pwd = os.environ('DB_PWD')
db_table = os.environ('DB_TABLE')

connection = pymysql.connect(
    host=db_host,
    user=db_user,
    password=db_pwd,
    database=db_name,
    cursorclass=pymysql.cursors.DictCursor
)

