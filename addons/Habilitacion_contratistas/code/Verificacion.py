import re
#-----------------------------------------------------------------
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def NumberIsLessThan(data, tam):
    """
        Método para verificar si dato ingresado es de tipo dígito y
        que este sea menor o igual al tamaño dado.
    """
    if len(data) <= tam and re.match(r'^[0-9]+$', data):
        return True
    return False
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def NumberIsBiggerThan(data, tam):
    """
        Método para verificar si dato ingresado es de tipo dígito y
        que este sea mayor o igual al tamaño dado.
    """
    if len(data) >= tam and re.match(r'^[0-9]+$', data):
        return True
    return False
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def NumberIs(data, tam):
    """
        Método para verificar si dato ingresado es de tipo dígito y
        que este sea igual al tamaño dado.
    """
    if len(data) == tam and re.match(r'^[0-9]+$', data):
        return True
    return False
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def EmailCorrect(email):
    """
        Método para verificar si dato ingresado es de tipo correo.
    """
    if re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return True
    return False
#-----------------------------------------------------------------
#-----------------------------------------------------------------