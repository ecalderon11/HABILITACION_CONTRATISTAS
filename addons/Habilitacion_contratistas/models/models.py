from odoo import models, fields

class Candidato(models.Model):
    _name = 'candidato'
    _description = 'Candidato'
    nombre = fields.Char(string='Nombre', required=True)

    # Definir los campos del modelo aquí

class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'

    # Definir los campos del modelo aquí
