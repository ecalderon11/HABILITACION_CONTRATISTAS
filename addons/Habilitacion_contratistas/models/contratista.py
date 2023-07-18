from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Contratista(models.Model):
    _name = 'contratista'
    _description = 'Solicitudes de candidatos hechas por el contratista'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    usuario             = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    fecha_realizacion   = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    dpi_search          = fields.Char(string='DPI', size=15)
    estado              = fields.Selection([
                            ('creado', 'Creado'),
                            ('enviado', 'Enviado'),
                            ('denegado_repeticion', 'Denegado por repetición'),
                            ('denegado_inexistencia', 'Denegado por inexistencia'),
                            ('denegado_lista_negra', 'Denegado por lista negra'),
                        ], string='Estado', default='creado', readonly=True)

    @api.model
    def eliminar_registros_vacios(self):
        registros_vacios = self.search([('id', '!=', self.id), ('estado', '=', 'creado')])
        registros_vacios.unlink()
    
    def create_request(self):
        candidato_obj = self.env['candidato']
        candidato = candidato_obj.search([('dpi', '=', self.dpi_search)], limit=1)
        if not candidato:
            candidato = candidato_obj.search([('dpi_formatted', '=', self.dpi_search)], limit=1)
        self.unlink()
        self.create({
            'estado': 'enviado',
        })
        self.write({ 'candidato_id': candidato.id })
        self.eliminar_registros_vacios()
        if candidato:
            if candidato.estado == 'activo':
                candidato.write({
                    'estado': 'autorizacion_solicitada',
                    'contratista_act': self.env.user.id,
                    'fecha_modif': datetime.now(),
                    'contratista_fec': datetime.now()
                })
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Solicitud enviada',
                        'message': 'Se ha enviado la solicitud del candidato indicado.',
                        'sticky': False
                    }
                }
            else:
                if candidato.estado == 'lista_negra':
                    self.write({ 'estado': 'lista_negra' })
                else:
                    self.write({ 'estado': 'denegado_repeticion' })
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Registro de candidato no válido',
                        'message': 'Comuníquese con el administrador para más información.',
                        'sticky': False
                    }
                }
        else:
            self.write({ 'estado': 'denegado_inexistencia' })
            return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'DPI inválido',
                        'message': 'Comuníquese con el administrador para más información.',
                        'sticky': False
                    }
                }
    
    def action_open_candidato(self):
        candidato_obj = self.env['candidato']
        candidato = candidato_obj.search([('dpi', '=', self.dpi_search)], limit=1)
        if not candidato:
            candidato = candidato_obj.search([('dpi_formatted', '=', self.dpi_search)], limit=1)
        self.eliminar_registros_vacios()
        if candidato:
            self.write({ 'candidato_id': candidato.id })
            return {
                'type': 'ir.actions.act_window',
                'name': 'Candidato',
                'res_model': 'candidato',
                'res_id': candidato.id,
                'view_mode': 'form',
                'view_type': 'form',
                'target': 'new',
            }
        else:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Nuevo candidato',
                'res_model': 'candidato',
                'view_mode': 'form',
                'view_type': 'form',
                'target': 'new',
                'context': {
                    'default_dpi': self.dpi_search,
                },
            }
