from odoo import models, fields

class Documento(models.Model):
    _name           = 'documento'
    _description    = 'Documento de solicitud'
    solicitud_id    = fields.Many2one('solicitud', 'Solicitud')
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    rutas_id        = fields.One2many('ruta', 'documento_id', string='Ruta')
    estado          = fields.Char(string='Estado', required=True, readonly=True)
    descripcion     = fields.Text(string='Descripción')
    fecha_creacion  = fields.Datetime(string='Fecha de creacion', readonly=True, default=fields.Datetime.now)

class Ruta(models.Model):
    _name           = 'ruta'
    _description    = 'Rutas de documentos'
    documento_id    = fields.Many2one('documento', 'Documento')
    ruta            = fields.Char(string='Ruta', required=True)
    openkm_uid      = fields.Char(string='OpenKM UID')
    campo           = fields.Char(string='Campo')

