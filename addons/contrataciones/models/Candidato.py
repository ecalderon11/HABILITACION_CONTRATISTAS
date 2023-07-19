from odoo import models, fields

class Candidato(models.Model):
    _name           = 'candidato'
    _description    = 'Modelo del candidato'
    solicitud_id    = fields.One2many('solicitud', 'candidato_id', string='Solicitudes')
    dpi             = fields.Char(string='DPI', required=True)
    nombre          = fields.Char(string='Nombre', required=True)
    pasaporte       = fields.Char(string='Pasaporte', size=13)
    usuario         = fields.Char(string='Usuario')
    apellido_1      = fields.Char(string='Primer apellido')
    apellido_2      = fields.Char(string='Segundo apellido')
    email_1         = fields.Char(string='Email 1')
    email_2         = fields.Char(string='Email 2')
