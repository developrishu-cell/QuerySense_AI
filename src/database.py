import os
import sys
import mysql.connector
from dotenv import load_dotenv
from src.exception import CustomException

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.environ["DB_PASSWORD"],
    "database": os.getenv("DB_NAME")
}

def db_connect():
    try:
        conn=mysql.connector.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        if conn.is_connected():
            return conn
    except Exception as e:
        raise CustomException(e,sys)
    