import re

def extract_currency(text):
    match = re.search(r"₹|\$", text)
    return match.group(0) if match else "NIL"
