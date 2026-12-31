import sys
from flask import Flask, jsonify
from src.exception import CustomException
from src.complaint_service import (data_update,get_complaints,get_complaints_by_code,get_statistics,resolve_complaint)

app=Flask(__name__)

@app.route("/complaints",methods=['GET'])
def complaints():
    try:
        records=get_complaints()
        return jsonify(records), 200
    except Exception as e:
        raise CustomException(e,sys)



@app.route("/complaints/<string:complaint_code>", methods=['GET'])
def complaint_details(complaint_code):
    try:
        record=get_complaints_by_code(complaint_code=complaint_code)

        if record is not None:
            return jsonify(record), 200
        else:
            return jsonify({"error":"Complaint not found"}), 404
    except Exception as e:
        raise CustomException(e,sys)



@app.route("/complaints/<string:complaint_code>/resolve",methods=['PATCH'])
def resolve(complaint_code):
    try:
        updated=resolve_complaint(complaint_code=complaint_code)

        if updated==1:
            return jsonify({"message":"Complaint resolved successfully"}), 200
        else:
            return jsonify({"error":"Complaint not found or already resloved"}), 409
    except Exception as e:
        raise CustomException(e,sys)



@app.route("/statistics",methods=['GET'])
def statistics():
    try:
        stats=get_statistics()
        pending=stats["pending"]
        resolved=stats["resolved"]
        total=stats["total"]

        return {"pending":pending,
                "resolved":resolved,
                "total":total}
    except Exception as e:
        raise CustomException(e,sys)




if __name__=="__main__":
    app.run(debug=True)