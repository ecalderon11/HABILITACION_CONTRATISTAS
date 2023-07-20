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
        view_id = self.env.ref('contrataciones.view_ruta_form').id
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
    
    @api.model
    def create(self, vals):
        record = super(Documento, self).create(vals)
        for ruta in record.rutas_id:
            #CODIGO DE OPENKM
            ruta.write({
                #AQUI SOBREESCRIBIR LOS CAMPOS
                'ruta': 'RUTA',
                'openkm_uid': 'OPENKM'
            })
        return record


class Ruta(models.Model):
    _name           = 'ruta'
    _description    = 'Rutas de documentos'
    documento_id    = fields.Many2one('documento', 'Documento')
    archivo         = fields.Binary(string='Archivo', required=True)
    ruta            = fields.Char(string='Ruta', required=True)
    openkm_uid      = fields.Char(string='OpenKM UID')
    campo           = fields.Char(string='Campo')

    def action_cargar(self):
        self.ensure_one()
        tmp_folder = '/mnt/extra-addons/contrataciones/tmp/'
        if not os.path.exists(tmp_folder):
            os.makedirs(tmp_folder)
        file_path = os.path.join(tmp_folder, uuid.uuid4()+'.pdf')
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(self.documento_adjunto))
        return {'type': 'ir.actions.act_window_close'}