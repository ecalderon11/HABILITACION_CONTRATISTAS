from odoo import models, fields, api
from odoo.exceptions import ValidationError
import os
import base64
from ..code.OKMDocuments import *
from datetime import *


document_api = OkmDocument('DR002637', '$Abc123+', 'http://10.240.66.28:8080/OpenKM')

class Documento(models.Model):
    _name           = 'documento'
    _description    = 'Documento de solicitud'
    solicitud_id    = fields.Many2one('solicitud', 'Solicitud')
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    rutas_id        = fields.One2many('ruta', 'documento_id', string='Ruta')
    estado          = fields.Char(string='Estado', required=True, readonly=True)
    descripcion     = fields.Text(string='Descripción', help='Detalle general de la evidencia a subir.')
    fecha_creacion  = fields.Datetime(string='Fecha de creación', readonly=True, default=fields.Datetime.now)
    cantidad_rutas = fields.Integer(compute='_compute_cantidad_rutas', string='Cantidad de archivos subidos', store=True)
    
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
            'target': 'new',
            'context': {
                'default_documento_id': self.id,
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
        if self.estado == 'autorizacion':
            self.solicitud_id.estado = 'providencia'
            self.solicitud_id.apr_gestor = self.env.user
        elif self.estado == 'providencia':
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
    
    def guardar_documento_rechazar(self):
        self.guardar_documento(self.rutas_id, self.solicitud_id)
        if self.estado == 'autorizacion':
            self.solicitud_id.estado = 'rechazada'
            self.solicitud_id.apr_gestor = self.env.user
        elif self.estado == 'providencia':
            self.solicitud_id.estado = 'rechazada'
            self.solicitud_id.apr_provid = self.env.user
        self.solicitud_id.fecha_fin_solic = datetime.now()
        self.solicitud_id.candidato_id.estado = 'activo'
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Candidato rechazado',
                    'message': 'El candidato ha sido rechazado con éxito.',
                    'sticky': False
                }
            }


class Ruta(models.Model):
    _name           = 'ruta'
    _description    = 'Rutas de documentos'
    documento_id    = fields.Many2one('documento', 'Documento')
    archivo         = fields.Binary(string='Archivo', required=True)
    ruta            = fields.Char(string='Ruta')
    openkm_uid      = fields.Char(string='OpenKM UID')
    campo           = fields.Char(string='Campo', help='Nombre del archivo.')
    nombre_archivo  = fields.Char(string='Nombre del archivo')

    @api.model
    def create(self, vals):
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/static/tmp/'
        if not os.path.exists(tmp_folder):
            os.makedirs(tmp_folder)
        record = super(Ruta, self).create(vals)
        if not record.documento_id.descripcion:
            raise ValidationError("Ingrese primero una descripción.")
        if not vals['campo']:
            raise ValidationError("Ingrese un nombre para identificar al archivo.")
        record.nombre_archivo = record.documento_id.descripcion + ' - '+  vals['campo'] + '.pdf'

        file_path = os.path.join(tmp_folder, record.nombre_archivo)
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(vals["archivo"]))
        record.archivo = False
        return record
    
    def descargar_archivo(self):
        tmp_folder = '/Habilitacion_contratistas/static/tmp/'
        #Codigo para descargar
        document_api.getDocument(self.openkm_uid, self.nombre_archivo)
        return {             
            'type': 'ir.actions.act_url',             
            'url': tmp_folder + self.nombre_archivo,             
            'target': 'new',             
            'download_filename': self.nombre_archivo,         
        }
    
       