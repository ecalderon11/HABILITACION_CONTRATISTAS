from odoo import models, fields

class Incidencia(models.Model):
    _name = 'contrataciones.incidencia'
    _description = 'Incidencia'

    razon = fields.Char(string='Razón')
    detalle = fields.Text(string='Detalle')
    tiempo_penalizacion = fields.Selection([('definido', 'Definido'), ('indefinido', 'Indefinido')], string='Tiempo de Penalización')
    fecha_penalizacion = fields.Date(string='Fecha Penalización')
    candidato_id = fields.Many2one('contrataciones.candidato', string='Candidato')