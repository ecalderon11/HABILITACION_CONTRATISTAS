from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'
    nombre      = fields.Char(string='Nombre', required=True)
    estado      = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)