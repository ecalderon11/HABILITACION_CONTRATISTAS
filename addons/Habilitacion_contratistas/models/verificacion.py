import re

def NumberIsLessThan(data, tam):
    if (len(data) > tam or not re.match(r'^[0-9]+$', data)):
        return True
    return False