from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime

class Contratista(models.Model):
    _name = 'contratista'
    _description = 'Solicitudes de candidatos hechas por el contratista'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    usuario             = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    fecha_realizacion   = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    dpi_search          = fields.Char(string='DPI', required=True, size=15)


    def action_open_candidato(self):
        candidato_obj = self.env['candidato']
        candidato = candidato_obj.search([('dpi', '=', self.dpi_search)], limit=1)
        if candidato:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Candidato',
                'res_model': 'candidato',
                'res_id': candidato.id,
                'view_mode': 'form',
                'view_type': 'form',
                'target': 'current',
            }
        else:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Nuevo candidato',
                'res_model': 'candidato',
                'view_mode': 'form',
                'view_type': 'form',
                'target': 'current',
                'context': {
                    'default_dpi': self.dpi_search,
                },
            }