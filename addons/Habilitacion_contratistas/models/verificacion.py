import re

def NumberIsLessThan(data, tam):
    if len(data) < tam or re.match(r'^[0-9]+$', data):
        return True
    return False

def EmailCorrect(email):
    if re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return True
    return False