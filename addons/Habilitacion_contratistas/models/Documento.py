from odoo import models, fields, api
from odoo.exceptions import ValidationError
import os
import base64
import uuid

class Documento(models.Model):
    _name           = 'documento'
    _description    = 'Documento de solicitud'
    solicitud_id    = fields.Many2one('solicitud', 'Solicitud')
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    rutas_id        = fields.One2many('ruta', 'documento_id', string='Ruta')
    estado          = fields.Char(string='Estado', required=True, readonly=True)
    descripcion     = fields.Text(string='Descripción')
    fecha_creacion  = fields.Datetime(string='Fecha de creacion', readonly=True, default=fields.Datetime.now)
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
    
    def guardar_documento(self):
        for ruta in self.rutas_id:
            #CODIGO DE OPENKM
            #Los archivos estan en /mnt/extra-addons/Habilitacion_contratistas/tmp/
            #Su nombre esta en ruta.nombre_archivo
            ruta.write({
                #AQUI SOBREESCRIBIR LOS CAMPOS
                'ruta': 'RUTA',
                'openkm_uid': 'OPENKM'
            })
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/tmp/'
        for filename in os.listdir(tmp_folder):
            file_path = os.path.join(tmp_folder, filename)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except Exception as e:
                pass
        if self.estado == 'autorizacion':
            self.solicitud_id.estado = 'providencia'
        elif self.estado == 'providencia':
            self.solicitud_id.estado = 'finalizada'
            self.solicitud_id.candidato_id.estado = 'activo'
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Documentos guardados',
                    'message': 'Los documentos han sido guardados con éxito.',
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
    campo           = fields.Char(string='Campo')
    nombre_archivo  = fields.Char(string='Nombre del archivo')

    @api.model
    def create(self, vals):
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/tmp/'
        if not os.path.exists(tmp_folder):
            os.makedirs(tmp_folder)
        vals["nombre_archivo"] = str(uuid.uuid4())
        file_path = os.path.join(tmp_folder, vals["nombre_archivo"] + '.pdf')
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(vals["archivo"]))
        vals["archivo"] = False
        return super(Ruta, self).create(vals)
    
    def descargar_archivo(self):
        #Codigo para descargar
        raise ValidationError(":D")