import re
import logging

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

def EvaluateDPI(dpi_search):
    print(dpi_search)
    if not NumberIs(dpi_search, 13):
        return False
    return True