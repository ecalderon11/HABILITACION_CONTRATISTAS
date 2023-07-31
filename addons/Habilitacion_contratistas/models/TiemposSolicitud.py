from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import *
    
class TiemposSolicitud(models.Model):
    _name           = 'solicitud.tiempos'
    _description    = 'Tiempos de solicitud de entrada y salida'
    estado          = fields.Many2one('solicitud.estado', readonly=True)
    solicitud_id    = fields.Many2one('solicitud', readonly=True)
    autor           = fields.Many2one('res.users', readonly=True)
    fecha_fin       = fields.Datetime(string='Fecha de finalización', readonly=True)
    fecha_inicio    = fields.Datetime(string='Fecha de inicio', readonly=True)