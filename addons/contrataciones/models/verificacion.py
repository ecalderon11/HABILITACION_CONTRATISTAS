from odoo import models, fields

class Verificacion(models.Model):
    _name = 'contrataciones.verificacion'
    _description = 'Verificacion de contratación'

    candidato_id = fields.Many2one('contrataciones.candidato', 
            'dpi',
            string='Candidato', 
            ondelete='cascade', 
            delegate=True,
            required=True)
    estado = fields.Selection([('proceso', 'En proceso'), ('aprobado', 'Aprobado')], 
            string='Estado', 
            default='proceso',
            required=True)
    
    _sql_constraints = [
        ('candidato_id_uniq', 'unique (candidato_id)',
            'El candidato a ingresar ya existe.'),
    ]