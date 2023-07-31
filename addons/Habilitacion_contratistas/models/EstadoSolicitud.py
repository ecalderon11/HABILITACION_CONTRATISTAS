from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import *
    
class EstadoSolicitud(models.Model):
    _name           = 'solicitud.estado'
    _description    = 'Estado de solicitud'
    estado          = fields.Char(string='Estado de la solicitud', readonly=True)