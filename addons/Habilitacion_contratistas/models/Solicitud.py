from odoo import models, fields, api
from odoo.exceptions import ValidationError
from ..code.verificacion import *

class Solicitud(models.Model):
    _name           = 'solicitud'
    _description    = 'Solicitudes realizadas' 
    _inherit        = 'candidato'   
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    contratista     = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    documentos_ids  = fields.One2many('documento', 'solicitud_id', string='Documentos')
    uid             = fields.Char(string='UID', readonly=True)
    dpi_search      = fields.Char(string='DPI')
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    fecha_providenc = fields.Datetime(string='Fecha de prueba')
    estado          = fields.Selection([
                        ('autorizacion', 'Autorización'),
                        ('providencia', 'Providencia'),
                        ('finalizada', 'Finalizada'),
                        ('rechazada', 'Rechazada'),
                    ], string='Estado', default='rechazada', readonly=True)
    

    def contratista_buscarCandidato(self):
        dpi_search = self.dpi_search
        if not EvaluateDPI(dpi_search):
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Formato inválido',
                    'message': 'Ingrese un formato de DPI válido.',
                    'sticky': False
                }
            }
        candidato = self.env['candidato'].search([('dpi', '=', self.dpi_search)])
        view_id = self.env.ref('Habilitacion_contratistas.view_candidato_form').id
        if candidato:
            if candidato.estado == 'activo':
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'Candidato',
                    'res_model': 'candidato',
                    'res_id': candidato.id,
                    'view_mode': 'form',
                    'view_id': view_id,
                    'target': 'new',
                }
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Búsqueda denegada',
                    'message': 'El candidato a buscar no se puede solicitar. Comuníquese con el administrador para más información.',
                    'sticky': False
                }
            }
        return {
            'type': 'ir.actions.act_window',
            'name': 'Formulario del Modelo',
            'res_model': 'candidato',
            'view_mode': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_dpi': self.dpi_search,
            },
        }
    def contratista_solicitarCandidato(self):
        self.eliminar_registros_vacios()
        dpi_search = self.dpi_search
        if not EvaluateDPI(dpi_search):
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Formato inválido',
                    'message': 'Ingrese un formato de DPI válido.',
                    'sticky': False
                }
            }
        candidato = self.env['candidato'].search([('dpi', '=', self.dpi_search)])
        if candidato:
            if candidato.estado == 'activo':
                candidato.write({'estado': 'en_proceso'})
                self.write({
                    'candidato_id': candidato,
                    'estado': 'autorizacion',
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
                        'message': 'El candidato ya ha sido ingresado a solicitud o existe alguna restricción con él. Comuníquese con el administrador para más información.',
                        'sticky': False
                    }
                }
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Candidato inexistente',
                    'message': 'Verifique el número de DPI o intente ingresar el candidato.',
                    'sticky': False
                }
            }
    @api.model
    def eliminar_registros_vacios(self):
        registros_vacios = self.search([('id', '!=', self.id), ('candidato_id', '=', False)])
        registros_vacios.unlink()

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        res = super(Solicitud, self).fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)
        if view_type == 'tree' and view_id == self.env.ref('Habilitacion_contratistas.view_rrhh_ver_autorizables').id:
            doc = etree.XML(res['arch'])
            for node in doc.xpath("//button[@name='gestor_aprobar']"):
                node.set('attrs', "{'invisible': [('fecha_providenc', '=', False)]}")
            res['arch'] = etree.tostring(doc)
        return res

    def gestor_aprobar(self):
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documento de validación',
            'res_model': 'documento',
            'view_mode': 'form',
            'target': 'current',
            'view_id': view_id,
            'context': {
                'default_estado': self.estado,
                'default_solicitud_id': self.id
            }
        } 
    def gestor_rechazar(self):
        self.candidato_id.write({'estado': 'activo'})
        self.write({'estado': 'rechazada'})

    def providencia_aprobar(self):
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documento de validación',
            'res_model': 'documento',
            'view_mode': 'form',
            'target': 'current',
            'view_id': view_id,
            'context': {
                'default_estado': self.estado,
                'default_solicitud_id': self.id
            }
        } 
    def providencia_rechazar(self):
        self.candidato_id.write({'estado': 'activo'})
        self.write({'estado': 'rechazada'})