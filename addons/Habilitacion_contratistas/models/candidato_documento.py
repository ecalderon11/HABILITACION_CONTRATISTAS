from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
from .verificacion import *
import os
import base64

class CandidatoDocumento(models.Model):
    _name = 'candidato_documento'
    _description = 'Documentos del candidato en su proceso'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    autor               = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    ruta                = fields.Char(string='Ruta del documento', required=True)
    fecha_creacion      = fields.Datetime(string='Fecha de creacion', readonly=True, default=fields.Datetime.now)
    estado              = fields.Selection([
                            ('autorizacion', 'Documento de autorización'),
                            ('providencia', 'Documento de prueba de providencia'),
                            ('lista_negra', 'Documento de lista negra')
                        ], string='Estado', readonly=True)