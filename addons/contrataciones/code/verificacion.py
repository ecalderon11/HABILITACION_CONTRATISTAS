import re

def NumberIsLessThan(data, tam):
    if len(data) <= tam and re.match(r'^[0-9]+$', data):
        return True
    return False

def NumberIsBiggerThan(data, tam):
    if len(data) >= tam and re.match(r'^[0-9]+$', data):
        return True
    return False

def NumberIs(data, tam):
    if len(data) == tam and re.match(r'^[0-9]+$', data):
        return True
    return False

def EmailCorrect(email):
    if re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return True
    return False

def EvaluateDPI(dpi):
    if not NumberIs(dpi, 13):
        return False
    return True