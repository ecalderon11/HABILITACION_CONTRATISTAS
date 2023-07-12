from odoo import models, fields

class Incidencia(models.Model):
    _name = 'contrataciones.incidencia'
    _description = 'Incidencia'

    razon = fields.Char(string='Razón', required=True)
    detalle = fields.Text(string='Detalle', required=True)
    tiempo_penalizacion = fields.Selection([('definido', 'Definido'), ('indefinido', 'Indefinido')], string='Tiempo de Penalización', required=True)
    fecha_penalizacion = fields.Date(string='Fecha Penalización')
    candidato_id = fields.Many2one('contrataciones.candidato', string='Candidato')
