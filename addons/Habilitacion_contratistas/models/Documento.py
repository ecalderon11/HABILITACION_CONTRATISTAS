from ..code.OKMDocuments import OkmDocument
from datetime import datetime, timedelta
from dotenv import load_dotenv
from odoo import models, fields, api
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
class Documento(models.Model):
    """
        Modelo utilizado para almacenar la información principal de todos los archivos y
        documentos a subir. Estos actuan como evidencia de la aprobación o rechazo de una
        solicitud en cualquier estado de esta.
    """
    _name           = 'documento'
    _description    = 'Documentos de evidencia'
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    estado          = fields.Many2one('solicitud.estado')
    solicitud       = fields.Many2one('solicitud', string='Solicitud')
    rutas           = fields.One2many('documento.ruta', 'documento')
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
        view_id = self.env.ref('Habilitacion_contratistas.view_ruta_form').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir archivo',
            'res_model' : 'documento.ruta',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'target'    : 'new',
            'context'   : {
                'default_documento': self.id,
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Subir_archivo_CV(self):
        """
            Método para subir específicamente un CV en el apartado de contratista
            al momento de realizar su solicitud de un nuevo candidato.
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv_ruta').id
        # Verifica si ya se ha subido un CV antes, si es así abre un form con la 
        # información de este CV.
        existe_cv = self.rutas.filtered(lambda ruta: ruta.cat_archivo == 'CV')
        if existe_cv:
            return {
                'type'      : 'ir.actions.act_window',
                'name'      : 'Subir CV',
                'res_model' : 'documento.ruta',
                'res_id'    :  existe_cv.id,
                'view_id'   :  view_id,
                'view_mode' : 'form',
                'target'    : 'new',
            }
        # Si no se ha subido un CV crea un nuevo form del modelo Ruta.
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir cv',
            'res_model' : 'documento.ruta',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'target'    : 'new',
            'context'   : {
                'default_documento'     : self.id,
                'default_cat_archivo'   : 'CV',
                'default_nombre_archivo': 'CV'
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Subir_archivo_DPI(self):
        """
            Método para subir específicamente un DPI en el apartado de contratista
            al momento de realizar su solicitud de un nuevo candidato.
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv_ruta').id
        # Verifica si ya se ha subido un DPI antes, si es así abre un form con la 
        # información de este DPI.
        existe_dpi = self.rutas.filtered(lambda ruta: ruta.cat_archivo == 'DPI')
        if existe_dpi:
            return {
                'type'      : 'ir.actions.act_window',
                'name'      : 'Subir DPI',
                'res_model' : 'documento.ruta',
                'res_id'    : existe_dpi.id,
                'view_id'   : view_id,
                'view_mode' : 'form',
                'target'    : 'new',
            }
        # Si no se ha subido un CV crea un nuevo form del modelo Ruta.
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir DPI',
            'res_model' : 'documento.ruta',
            'view_mode' : 'form',
            'view_id'   : view_id,
            'target'    : 'new',
            'context'   : {
                'default_documento'     : self.id,
                'default_cat_archivo'   : 'DPI',
                'default_nombre_archivo': 'DPI'
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Guardar_documento(self, rutas, solicitud):
        """
            Método para guardar documentos que se encuentran en /tmp/ 
            en OpenKM y eliminarlos de /tmp/ 
        """
        # Guardar documentos del archivo /tmp/ en OpenKM
        for ruta in rutas:
            path_dst    = solicitud.path_folder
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
    def Contratista_aprobar_solicitud(self):
        """
            Método para aprobar la solicitud desde el lado del contratista
            verificando la existencia de los documentos CV y DPI
        """
        # Verificar la existencia del documento CV
        existe_cv = self.rutas.filtered(lambda ruta: ruta.cat_archivo == 'CV')
        if not existe_cv or not existe_cv.nombre_archivo:
            return {
                    'type'  : 'ir.actions.client',
                    'tag'   : 'display_notification',
                    'params': {
                        'sticky'    : False,
                        'title'     : 'Error en CV',
                        'message'   : 'Por favor suba un CV válido.',
                    }
                }
        # Verificar la existencia del documento DPI
        existe_dpi = self.rutas.filtered(lambda ruta: ruta.cat_archivo == 'DPI')
        if not existe_dpi or not existe_dpi.nombre_archivo:
            return {
                    'type'  : 'ir.actions.client',
                    'tag'   : 'display_notification',
                    'params': {
                        'sticky'    : False,
                        'title'     : 'Error en DPI',
                        'message'   : 'Por favor suba un documento de DPI válido.',
                    }
                }
        # Crea la carpeta en OpenKM 
        self.solicitud.write({
            'path_folder'   : document_api.create_new_folder_request(
                                    datetime.now().year, 
                                    datetime.now().month, 
                                    datetime.now().day,
                                    'SOLI'+str(self.solicitud.id)+'-'+ self.solicitud.dpi_search
                                ),
        })
        # Inicia el registro de tiempo para el gestor
        estado  = self.env['solicitud.estado'].search([('codigo', '=', 'gestor')]) 
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'solicitud'     : self.solicitud.id,
        })
        # Guarda los documentos subidos en OpenKM
        self.Guardar_documento(self.rutas, self.solicitud)
        # Actualiza los datos de candidato
        candidato = self.env['candidato'].search([('dpi', '=', self.solicitud.dpi_search)])
        candidato.write({
            'estado'        : 'en_proceso',
            'fecha_ingreso' : datetime.now()
        })
        # Actualiza los datos de solicitud
        self.solicitud.write({
            'estado'            : estado,
            'candidato'         : candidato,
            'fecha_solicitud'   : datetime.now(),
            'contratista'       : self.env.user
        })
        # Regresa un mensaje de éxito
        return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    : False,
                    'title'     : 'Candidato solicitado',
                    'message'   : 'El candidato ha sido solicitado con éxito.',
                }
            }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Generico_aprobar_solicitud(self):
        """
            Método para cambiar el estado de la solicitud actual al 
            siguiente paso y actualizar los datos de la solicitud así como 
            crear un nuevo registro de tipo solicitud.tiempos
        """
        self.Guardar_documento(self.rutas, self.solicitud)
        # Pasar del estado actual al siguiente
        if self.solicitud.estado.codigo == 'probidad2':     # Estado de probidad programada -> Finalizado
            self.solicitud.Cambiar_a_siguiente_tiempo('final')
            solicitud_tiempo            = self.solicitud.tiempos.filtered(lambda tiempo: tiempo.estado.codigo == 'final')
            solicitud_tiempo.fecha_fin  = datetime.now()
            solicitud_tiempo.autor      = self.env.user
            self.solicitud.candidato.estado = 'activo'
            self.solicitud.fecha_fin_solic  = datetime.now()
        # Regresa un pop-up indicando el éxito de la solicitud
        return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Solicitud aprobada',
                    'message'   : 'Los documentos han sido guardados y la solicitud ha sido aprobada con éxito.',
                }
            }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Generico_rechazar_solicitud(self):
        """
            Método para rechazar la solicitud actual al y actualizar los 
            datos de la solicitud.
        """
        # Guardar los documentos subidos en OpenKM
        self.Guardar_documento(self.rutas, self.solicitud)
        # Pasar del estado actual al rechazado
        self.solicitud.Cambiar_a_siguiente_tiempo('rechazo')
        solicitud_tiempo            = self.solicitud.tiempos.filtered(lambda tiempo: tiempo.estado.codigo == 'rechazo')
        solicitud_tiempo.fecha_fin  = datetime.now()
        solicitud_tiempo.autor      = self.env.user

        # Modificar el estado de candidato y aplicar el tiempo de espera para aplicar
        # a su siguiente proceso
        self.solicitud.candidato.estado = 'hold'
        # Establecer el tiempo de 'hold'
        meses_hold = self.env['ir.config_parameter'].sudo().get_param('Habilitacion_contratistas.meses_hold', default='6')
        self.solicitud.fecha_fin_solic      = datetime.now()
        self.solicitud.candidato.fecha_hold = datetime.now() + timedelta(int(meses_hold) * 30)
        # Regresar un pop-up indicando que la solicitud ha sido rechazada
        return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Candidato rechazado',
                    'message'   : 'El candidato ha sido rechazado con éxito.',
                }
            }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------