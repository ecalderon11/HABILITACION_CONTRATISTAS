from odoo import models, fields

class Solicitud(models.Model):
    _name           = 'solicitud'
    _description    = 'Solicitudes realizadas'    
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    contratista     = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    documentos_ids  = fields.One2many('documento', 'solicitud_id', string='Documentos')
    uid             = fields.Char(string='UID')
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    estado          = fields.Selection([
                        ('autorizacion', 'Autorización'),
                        ('providencia', 'Providencia'),
                        ('finalizada', 'Finalizada'),
                        ('rechazada', 'Rechazada'),
                    ], string='Estado', default='autorizacion', readonly=True)
