#from addons.Habilitacion_contratistas.code.OKMDocuments import OkmDocument
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from ..code.verificacion import *
from ..code.OKMDocuments import *
from datetime import *

document_api = OkmDocument('DR002637', '$Abc123+', 'http://10.240.66.28:8080/OpenKM')

class Solicitud(models.Model):
    _name           = 'solicitud'
    _description    = 'Solicitudes realizadas'   
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    contratista     = fields.Many2one('res.users', string='Contratista', readonly=True, default=lambda self: self.env.user)
    apr_gestor      = fields.Many2one('res.users', string='Gestor que aprobó', readonly=True)
    apr_provid      = fields.Many2one('res.users', string='Usuario que aprobó providencia', readonly=True)
    prog_provid     = fields.Many2one('res.users', string='Usuario que programó providencia', readonly=True)
    documentos_ids  = fields.One2many('documento', 'solicitud_id', string='Documentos')
    path_folder     = fields.Char(string='Path Folder', readonly=True)
    dpi_search      = fields.Char(string='DPI')
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True, default=fields.Datetime.now)
    fecha_fin_solic = fields.Datetime(string='Fecha de fin de solicitud', readonly=True)
    fecha_prov_crea = fields.Datetime(string='Fecha de creación de prueba')
    fecha_prov_prog = fields.Datetime(string='Fecha de prueba programada')
    estado          = fields.Selection([
                        ('buscado', 'Buscado'),
                        ('autorizacion', 'Autorización'),
                        ('providencia', 'Providencia'),
                        ('finalizada', 'Finalizada'),
                        ('rechazada', 'Rechazada'),
                    ], string='Estado', default='buscado', readonly=True)
    
    def delete_empty_fields(self):
        registros_vacios = self.search([('id', '!=', self.id), ('candidato_id', '=', False)])
        registros_vacios.unlink()

    def contratista_buscarCandidato(self):
        self.delete_empty_fields()
        dpi_search = self.dpi_search
        if not dpi_search or not EvaluateDPI(dpi_search):
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Formato inválido',
                    'message': 'Ingrese un formato de DPI válido.',
                    'sticky': False
                }
            }
        municipio = self.env['municipio'].search([('codigo', '=', dpi_search[-4:])], limit=1)
        if not municipio:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Formato inválido',
                    'message': 'Los últimos 4 dígitos del DPI no corresponden a ningún municipio registrado.',
                    'sticky': False
                }
            }
        candidato = self.env['candidato'].search([('dpi', '=', dpi_search)])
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
                    'message': 'El candidato a buscar no se puede solicitar. Comuníquese con el gestor para más información.',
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
                'default_dpi': dpi_search,
                'default_departamento_id': municipio.departamento_id.id,
                'default_municipio_id': municipio.id,
            },
        }
    def contratista_solicitarCandidato(self):
        self.delete_empty_fields()
        dpi_search = self.dpi_search
        if not dpi_search or not EvaluateDPI(dpi_search):
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Formato inválido',
                    'message': 'Ingrese un formato de DPI válido.',
                    'sticky': False
                }
            }
        candidato = self.env['candidato'].search([('dpi', '=', dpi_search)])
        if candidato:
            if candidato.estado == 'activo':

                year = datetime.now().year
                month = datetime.now().month
                day = datetime.now().day
                id_request = 'SOLI'+str(self.id)+'-'+ dpi_search #ID_SOLICITUD?

                path_folder = document_api.create_new_folder_request(year, month, day, id_request)
                self.write({
                    'path_folder': path_folder
                })
                view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv').id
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
            else:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Registro de candidato no válido',
                        'message': 'El candidato ya ha sido ingresado a solicitud o existe alguna restricción con él. Comuníquese con el gestor para más información.',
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

    def providencia_programar(self):
        view_id = self.env.ref('Habilitacion_contratistas.view_providencia_programar').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documento de validación',
            'res_model': 'solicitud',
            'view_mode': 'form',
            'target': 'new',
            'view_id': view_id,
            'res_id': self.id,
        } 
    def write(self, vals):
        if 'fecha_prov_prog' in vals:
            fecha = datetime.strptime(vals['fecha_prov_prog'].split()[0], '%Y-%m-%d')
            if fecha < datetime.now():
                raise ValidationError("La fecha debe ser mayor o igual que la fecha actual.")
            self.fecha_prov_crea = datetime.now()
            self.prog_provid = self.env.user
        return super(Solicitud, self).write(vals)

    def aprobar_gestor(self):
        self.estado = 'providencia'
        self.apr_gestor = self.env.user
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Candidato aprobado',
                'message': 'El candidato ha sido aprobado con éxito.',
                'sticky': False
            }
        }
    
    def aprobar(self):
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento_aprobar').id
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
    def rechazar(self):
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento_denegar').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documento de denegación',
            'res_model': 'documento',
            'view_mode': 'form',
            'target': 'current',
            'view_id': view_id,
            'context': {
                'default_estado': self.estado,
                'default_solicitud_id': self.id
            }
        } 