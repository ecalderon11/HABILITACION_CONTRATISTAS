from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    estado          = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)
    
    _sql_constraints = [
        ('candidato_id_uniq', 'unique (candidato_id)', 'El candidato ya esta ingresado.'),
    ]