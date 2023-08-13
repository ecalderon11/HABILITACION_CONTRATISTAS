from ..code.OKMDocuments import OkmDocument
from datetime import datetime
from dotenv import load_dotenv
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import os
#-----------------------------------------------------------------
#-----------------------------------------------------------------
env_path = '/mnt/extra-addons/Habilitacion_contratistas/.env'
load_dotenv(dotenv_path=env_path)
tmp_folder = os.getenv('TMP_FOLDER')
document_api = OkmDocument(os.getenv('OPENKM_USER'), os.getenv('OPENKM_PASSWORD'), os.getenv('OPENKM_URL'))
tiempo_hold = 6
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class DocumentoIncidencia(models.Model):
    """
        Modelo utilizado para almacenar la información principal de todos los archivos y
        documentos a subir. Estos actuan como evidencia de la aprobación o rechazo de una
        incidencia en cualquier estado de esta.
    """
    _name           = 'candidato.incidencia.documento'
    _description    = 'Documentos de evidencia'
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    estado          = fields.Many2one('candidato.incidencia.estado')
    incidencia      = fields.Many2one('candidato.incidencia', string='Incidencia')
    rutas           = fields.One2many('candidato.incidencia.documento.ruta', 'documento')
    descripcion     = fields.Text(string='Descripción', help='Detalle general de la evidencia a subir.')
    fecha_creacion  = fields.Datetime(string='Fecha de creación', readonly=True, default=fields.Datetime.now)
    cantidad_rutas  = fields.Integer(compute='_compute_cantidad_rutas', string='Cantidad de archivos subidos', store=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('rutas')
    def _compute_cantidad_rutas(self):
        """
            Método que calcula la cantidad de rutas creadas (archivos subidos)
        """
        for documento in self:
            documento.cantidad_rutas = len(documento.rutas)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Subir_archivo_generico(self):
        """
            Método que abre un form del modelo Ruta para subir un archivo.
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_ruta_form').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir archivo',
            'res_model' : 'candidato.incidencia.documento.ruta',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'target'    : 'new',
            'context'   : {
                'default_documento': self.id,
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Guardar_documento(self, rutas, incidencia):
        """
            Método para guardar documentos que se encuentran en /tmp/ 
            en OpenKM y eliminarlos de /tmp/ 
        """
        # Verifica la existencia de un folder para subir los documentos, si no existe
        # lo crea
        if not incidencia.path_folder:
            self.incidencia.write({
                'path_folder':  document_api.create_new_folder_request(
                                    datetime.now().year, 
                                    datetime.now().month, 
                                    datetime.now().day,
                                    'INCID'+str(self.incidencia.id)+'-'+ self.incidencia.candidato.dpi
                                )
            })
        # Guardar documentos del archivo /tmp/ en OpenKM
        for ruta in rutas:
            path_dst    = incidencia.path_folder
            uuid_file   = document_api.uploadDocument(tmp_folder + ruta.nombre_archivo, path_dst, ruta.nombre_archivo )
            ruta.write({
                'ruta'    : path_dst + ruta.nombre_archivo,
                'openkm_uid'        : uuid_file
            })
        # Eliminar archivos de /tmp/
        for filename in os.listdir(tmp_folder):
            file_path = os.path.join(tmp_folder, filename)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except Exception as e:
                pass
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Gestor_solicitar(self):
        """
            Método para iniciar la solicitud de incidencia desde el gestor
        """
        if self.cantidad_rutas == 0:
            raise ValidationError("Para solicitar la incidencia debe de subir el formulario de baja.")
        self.Guardar_documento(self.rutas, self.incidencia)
        self.incidencia.Cambiar_a_siguiente_fase('verificarCesegua')
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'sticky'    :  False,
                'title'     : 'Solicitud de incidencia enviada',
                'message'   : 'La solicitud de incidencia ha sido enviada a CESEGUA para su verificación.',
            }
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Gestor_autorizar(self):
        """
            Método para pasar de la verificacion del gestor a la verificacion
            y aprobacion por parte de CESEGUA
        """
        self.Guardar_documento(self.rutas, self.incidencia)
        self.incidencia.Cambiar_a_siguiente_fase('aprobarCesegua')
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'sticky'    :  False,
                'title'     : 'Solicitud de incidencia enviada',
                'message'   : 'La solicitud de incidencia ha sido enviada a CESEGUA para su verificación final.',
            }
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Cesegua_aprobar(self):
        """
            Método para aprobar una solicitud de incidencia por parte de 
            CESEGUA
        """
        self.Guardar_documento(self.rutas, self.incidencia)
        # Verifica si la incidencia será de tipo baja o amonestacion
        incidencia = self.incidencia
        if incidencia.tipo_penalizacion == 'baja':
            # Actualiza los datos de incidencia para mover al candidato a lista_negra
            incidencia.candidato.estado = 'lista_negra'
            # Actualiza la solicitud para colocarla como "rechazada" si es que esta se encuentra activa
            # o en proceso
            solicitud = incidencia.candidato.solicitudes.filtered(lambda solicitud: solicitud.estado.codigo != "final" and solicitud.estado.codigo != "rechazo")
            if solicitud:
                # Termina el registro del tiempo del proceso actual
                solicitud.Cambiar_a_siguiente_tiempo('rechazo')
        # Termina el regisitro de las fases de la solicitud de incidencia
        incidencia.Cambiar_a_siguiente_fase('aprobar')
        incidencia_fase             = incidencia.fases.filtered(lambda fase: fase.estado == incidencia.estado)
        incidencia_fase.fecha_fin   = datetime.now()
        incidencia_fase.autor       = self.env.user
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'sticky'    :  False,
                'title'     : 'Solicitud de incidencia aprobada',
                'message'   : 'Se ha aplicado la penalización correspondiente al candidato.',
            }
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Cesegua_rechazar(self):
        """
            Método para rechazar una solicitud de incidencia por parte de 
            CESEGUA
        """
        self.Guardar_documento(self.rutas, self.incidencia)
        # Rechaza la solicitud de incidencia que se ha enviado
        incidencia = self.incidencia
        incidencia.Cambiar_a_siguiente_fase('rechazo')
        incidencia_fase             = incidencia.fases.filtered(lambda fase: fase.estado == incidencia.estado)
        incidencia_fase.fecha_fin   = datetime.now()
        incidencia_fase.autor       = self.env.user
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'sticky'    :  False,
                'title'     : 'Solicitud de incidencia rechazada',
                'message'   : 'Se ha cancelado la solicitud de incidencia al candidato.',
            }
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------