import sys
from src.database import db_connect
from src.exception import CustomException

def delete_expired_complaints():
    conn=None
    cursor=None

    try:
        conn=db_connect()
        cursor=conn.cursor()

        cursor.execute("DELETE FROM complaints WHERE status='Resolved' AND resolved_at<=UTC_TIMESTAMP() - INTERVAL 10 DAY")

        conn.commit()
        pass
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)
    finally:
        if conn is not None:
            conn.close()
        if cursor is not None:
            cursor.close()