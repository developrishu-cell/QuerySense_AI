import sys
import re
from src.exception import CustomException

def clean_text(text):
    try:
        text = str(text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    except Exception as e:
        CustomException(e,sys)