from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime

class Contratista(models.Model):
    _name = 'contratista'
    _description = 'Solicitudes de candidatos hechas por el contratista'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    usuario             = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    fecha_realizacion   = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)

    @api.model
    def create(self, values):
        candidato_id = values.get('candidato_id')
        if candidato_id:
            candidato = self.env['candidato'].browse(candidato_id)
            if candidato.estado == 'activo':
                candidato.estado = 'autorizacion_solicitada'
                candidato.contratista_act = self.env.user
                candidato.fecha_modif = candidato.contratista_fec = datetime.now()
                record = super(Contratista, self).create(values)
                return record
            raise ValidationError("Registro de candidato no válido. Comuníquese con el administrador para más información.")
        raise ValidationError("Ingrese un DPI válido de un candidato registrado. Comuníquese con el administrador para más información.")