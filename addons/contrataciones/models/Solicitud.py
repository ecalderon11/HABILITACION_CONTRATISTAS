from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Solicitud(models.Model):
    _name           = 'solicitud'
    _description    = 'Solicitudes realizadas'    
    candidato_id    = fields.Many2one('candidato', 'Candidato', required=True)
    contratista     = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    documentos_ids  = fields.One2many('documento', 'solicitud_id', string='Documentos')
    uid             = fields.Char(string='UID', readonly=True)
    dpi_search      = fields.Char(string='DPI')
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    estado          = fields.Selection([
                        ('autorizacion', 'Autorización'),
                        ('providencia', 'Providencia'),
                        ('finalizada', 'Finalizada'),
                        ('rechazada', 'Rechazada'),
                    ], string='Estado', default='autorizacion', readonly=True)


    def candidato_buscar(self):
        candidato_obj = self.env['candidato']
        cand = candidato_obj.search([('dpi', '=', self.dpi_search)], limit=1)
        if not cand:
            cand = candidato_obj.search([('dpi_formatted', '=', self.dpi_search)], limit=1)
        view_id = self.env.ref('contrataciones.view_candidato_form').id
        if cand:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Candidato',
                'res_model': 'candidato',
                'res_id': cand.id,
                'view_mode': 'form',
                'view_id': view_id,
                'target': 'current',
                'context': {
                    'form_view_initial_mode': 'edit',
                },
            }
        else:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Nuevo candidato',
                'res_model': 'candidato',
                'view_mode': 'form',
                'view_id': view_id,
                'target': 'current',
                'context': {
                    'default_dpi': self.dpi_search,
                },
            }
    def autorizacion_solicitar(self):
        candidato_obj = self.env['candidato']
        cand = candidato_obj.search([('dpi', '=', self.dpi_search)], limit=1)
        if not cand:
            cand = candidato_obj.search([('dpi_formatted', '=', self.dpi_search)], limit=1)
        self.eliminar_registros_vacios()
        if cand:
            if cand.estado == 'activo':
                cand.write({'estado': 'en_proceso'})
                self.write({
                    'candidato_id': cand,
                    'uid': "UID"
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
            return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'DPI inválido',
                        'message': 'Comuníquese con el administrador para más información.',
                        'sticky': False
                    }
                }
    @api.model
    def eliminar_registros_vacios(self):
        registros_vacios = self.search([('id', '!=', self.id), ('candidato_id', '=', False)])
        registros_vacios.unlink()