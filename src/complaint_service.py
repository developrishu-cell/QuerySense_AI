import sys
from src.exception import CustomException
from src.database import db_connect
from src.text_preprocessing import clean_text
from src.classifier import prediction
from datetime import datetime, timedelta, timezone


def data_update():
    conn=None
    cursor=None

    try:
        conn = db_connect()
        cursor=conn.cursor()
        cursor.execute("SELECT id, message FROM complaints WHERE category IS NULL ORDER BY id LIMIT 100")
        complaints=cursor.fetchall()

        for id, message in complaints:
            result=prediction(message)
            predict_id=result["predict_id"]
            predict_text=result["predict_text"]
            complaint_code=f"{predict_id:02d}-{datetime.now():%Y%m%d}-{id:06d}"
            cursor.execute("UPDATE complaints SET category=%s,complaint_code=%s where id=%s",(predict_text,complaint_code,id))

        conn.commit()
        return len(complaints)

    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)
    
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()



def get_complaints():
    conn=None
    cursor=None

    try:
        conn=db_connect()
        cursor=conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM complaints")
        records=cursor.fetchall()
        return records
    
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


def get_complaints_by_code(complaint_code):
    conn=None
    cursor=None

    try:
        conn=db_connect()
        cursor=conn.cursor()

        cursor.execute("SELECT * FROM complaints WHERE complaint_code= %s", (complaint_code,))
        complaint=cursor.fetchone()
        return complaint
    
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()



def resolve_complaint(complaint_code):
    conn=None
    cursor=None
    
    try:
        conn=db_connect()
        cursor=conn.cursor()

        resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)
        cursor.execute("UPDATE complaints SET status= 'Resolved', resolved_at=%s WHERE complaint_code=%s AND status= 'Pending'",
                        (resolved_at,complaint_code))
        updated = cursor.rowcount
        conn.commit()
        return updated
        
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)
    
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


def get_statistics():
    conn=None
    cursor=None
    
    try:
        conn=db_connect()
        cursor=conn.cursor()

        cursor.execute("SELECT COUNT(status) FROM complaints WHERE status='Pending'")
        pending=cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(status) FROM complaints WHERE status='Resolved'")
        resolved=cursor.fetchone()[0]

        return {
            "pending":pending,
            "resolved":resolved,
            "total":pending+resolved
        }
        
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise CustomException(e,sys)
    
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()