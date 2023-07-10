from odoo import models, fields

class Prueba(models.Model):
    _name = 'contrataciones.prueba'
    _description = 'Prueba de contratación'

    candidato_id = fields.Many2one('contrataciones.candidato', string='Candidato')
    estado = fields.Selection([('proceso', 'En proceso'), ('aprobado', 'Aprobado')], string='Estado')