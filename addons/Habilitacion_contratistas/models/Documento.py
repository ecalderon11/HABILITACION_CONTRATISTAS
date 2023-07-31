from odoo import models, fields, api
from odoo.exceptions import ValidationError
import os
from ..code.OKMDocuments import *
from ..code.pdf_compress import *
from datetime import *


document_api = OkmDocument('DR002637', '$Abc123+', 'http://10.240.66.28:8080/OpenKM')

class Documento(models.Model):
    _name           = 'documento'
    _description    = 'Documento de solicitud'
    solicitud       = fields.Many2one('solicitud', 'Solicitud')
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    estado          = fields.Many2one('solicitud.estado', readonly=True)
    rutas_id        = fields.One2many('ruta', 'documento_id', string='Ruta')
    descripcion     = fields.Text(string='Descripción', help='Detalle general de la evidencia a subir.')
    fecha_creacion  = fields.Datetime(string='Fecha de creación', readonly=True, default=fields.Datetime.now)
    cantidad_rutas  = fields.Integer(compute='_compute_cantidad_rutas', string='Cantidad de archivos subidos', store=True)
    
    @api.depends('rutas_id')
    def _compute_cantidad_rutas(self):
        for documento in self:
            documento.cantidad_rutas = len(documento.rutas_id)

    def action_subir_archivo(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_ruta_form').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Subir archivo',
            'res_model': 'ruta',
            'view_mode': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_documento_id': self.id,
            },
        }

    def subir_cv(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv_ruta').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        existe_cv = self.rutas_id.filtered(lambda ruta: ruta.campo == 'CV')
        if existe_cv:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Subir archivo',
                'res_model': 'ruta',
                'view_mode': 'form',
                'view_id': view_id,
                'res_id': existe_cv.id,
                'target': 'new',
            }
        self.descripcion = "Documentos personales"
        return {
            'type': 'ir.actions.act_window',
            'name': 'Subir archivo',
            'res_model': 'ruta',
            'view_mode': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_documento_id': self.id,
                'default_campo': 'CV',
                'default_campo_contrat': 'CV'
            },
        }
    
    def subir_dpi(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv_ruta').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        existe_dpi = self.rutas_id.filtered(lambda ruta: ruta.campo == 'DPI')
        if existe_dpi:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Subir archivo',
                'res_model': 'ruta',
                'view_mode': 'form',
                'view_id': view_id,
                'res_id': existe_dpi.id,
                'target': 'new',
            }
        self.descripcion = "Documentos personales"
        return {
            'type': 'ir.actions.act_window',
            'name': 'Subir archivo',
            'res_model': 'ruta',
            'view_mode': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_documento_id': self.id,
                'default_campo': 'DPI',
                'default_campo_contrat': 'DPI'
            },
        }
    
    def guardar_documento(self, rutas_id, solicitud_id):
        for ruta in rutas_id:
            #Los archivos estan en /mnt/extra-addons/Habilitacion_contratistas/tmp/
            #Su nombre esta en ruta.nombre_archivo
            path_src_file = '/mnt/extra-addons/Habilitacion_contratistas/static/tmp/' + ruta.nombre_archivo 
            path_dst = solicitud_id.path_folder
            uuid_file = document_api.uploadDocument(path_src_file, path_dst, ruta.nombre_archivo )
            ruta.write({
                #AQUI SOBREESCRIBIR LOS CAMPOS
                'ruta': path_dst + ruta.nombre_archivo,
                'openkm_uid': uuid_file
            })
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/static/tmp/'
        for filename in os.listdir(tmp_folder):
            file_path = os.path.join(tmp_folder, filename)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except Exception as e:
                pass
    
    def guardar_documento_aprobar(self):
        self.guardar_documento(self.rutas_id, self.solicitud_id)
        if self.estado == 'providencia':
            self.solicitud_id.estado = 'finalizada'
            self.solicitud_id.apr_provid = self.env.user
            self.solicitud_id.candidato_id.estado = 'activo'
            self.solicitud_id.fecha_fin_solic = datetime.now()
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Documentos guardados',
                    'message': 'Los documentos han sido guardados con éxito.',
                    'sticky': False
                }
            }
    
    def guardar_documento_contratista(self):
        existe_cv = self.rutas_id.filtered(lambda ruta: ruta.campo == 'CV')
        if not existe_cv or not existe_cv.nombre_archivo:
            return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Error en CV',
                        'message': 'Por favor suba un CV válido.',
                        'sticky': False
                    }
                }
        existe_dpi = self.rutas_id.filtered(lambda ruta: ruta.campo == 'DPI')
        if not existe_dpi or not existe_dpi.nombre_archivo:
            return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Error en DPI',
                        'message': 'Por favor suba un documento de DPI válido.',
                        'sticky': False
                    }
                }
        self.guardar_documento(self.rutas_id, self.solicitud_id)
        self.solicitud_id.estado = 'autorizacion'
        candidato = self.env['candidato'].search([('dpi', '=', self.solicitud_id.dpi_search)])
        candidato.write({
            'estado': 'en_proceso',
            'fecha_ingreso': datetime.now()
        })
        self.solicitud_id.write({
            'candidato_id': candidato,
            'estado': 'autorizacion',
            'fecha_solicitud': datetime.now()
        })
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Candidato solicitado',
                    'message': 'El candidato ha sido solicitado con éxito.',
                    'sticky': False
                }
            }
    
    def guardar_documento_rechazar(self):
        self.guardar_documento(self.rutas_id, self.solicitud_id)
        if self.estado == 'autorizacion':
            self.solicitud_id.estado = 'rechazada'
            self.solicitud_id.apr_gestor = self.env.user
            self.solicitud_id.candidato_id.estado = 'activo'
        elif self.estado == 'providencia':
            self.solicitud_id.estado = 'rechazada'
            self.solicitud_id.apr_provid = self.env.user
            self.solicitud_id.candidato_id.estado = 'hold'
            self.solicitud_id.fecha_hold = datetime.now() + timedelta(6 * 30)
        self.solicitud_id.fecha_fin_solic = datetime.now()
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Candidato rechazado',
                    'message': 'El candidato ha sido rechazado con éxito.',
                    'sticky': False
                }
            }

