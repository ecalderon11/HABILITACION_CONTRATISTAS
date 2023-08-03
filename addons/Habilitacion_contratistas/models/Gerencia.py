from odoo import models, fields, api


class Gerencia (models.Model):
    _name = 'gerencia'
    _description = 'Gerencias de la empresa'
    codigo = fields.Integer(string = 'Codigo')
    nombre = fields.Char(string = 'Nombre')
    