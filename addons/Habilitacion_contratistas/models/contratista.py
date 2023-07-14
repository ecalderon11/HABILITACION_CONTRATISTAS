from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Contratista(models.Model):
    _name = 'contratista'
    _description = 'Solicitudes de candidatos hechas por el contratista'
    usuario = fields.Char(string='Usuario')
    fecha_realizacion = fields.Date(string='Fecha de realización')
    candidato_id = fields.Many2one('candidato', 'Candidato')
