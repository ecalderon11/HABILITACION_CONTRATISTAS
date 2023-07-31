from ..code.OKMDocuments import *
from ..code.verificacion import *
from datetime import *
from dotenv import load_dotenv
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import os
#-----------------------------------------------------------------
#-----------------------------------------------------------------
env_path = '/mnt/extra-addons/Habilitacion_contratistas/.env'
load_dotenv(dotenv_path=env_path)
document_api = OkmDocument(os.getenv('OPENKM_USER'), os.getenv('OPENKM_PASSWORD'), os.getenv('OPENKM_URL'))
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Solicitud(models.Model):
    """
        Modelo que permite llevar un regitro único de la solicitud pudiendo ser aprobada, modificada
        o rechazada. Esta tiene los atributos para enlazarla con:
            - 1 Candidato
            - 1 Estado
            - X Registros de tiempo entre fases de la solicitud
            - X Documentos de evidencia
    """
    _name           = 'solicitud'
    _description    = 'Solicitudes realizadas'   
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    estado          = fields.Many2one('solicitud.estado', readonly=True)
    documentos_ids  = fields.One2many('documento', 'solicitud_id', string='Documentos')
    tiempos         = fields.One2many('solicitud.tiempos', 'solicitud_id')
    dpi_search      = fields.Char(string='DPI')
    path_folder     = fields.Char(string='Path Folder', readonly=True)
    fecha_fin_solic = fields.Datetime(string='Fecha de fin de solicitud', readonly=True)
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Eliminar_campos_vacios(self):
        """
            Eliminación de registros de solicitudes de candidatos vacios creados en la búsqueda
            de un nuevo candidato por parte del contratista.
        """
        registros_vacios = self.search([('id', '!=', self.id), ('candidato_id', '=', False)])
        registros_vacios.unlink()
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Contratista_buscar_candidato(self):
        """
            Método que verifica el DPI ingresado por parte del contratista y búsca entre los
            candidatos el DPI regresando un formulario con la información del candidato si 
            este es encontrado, de lo contrario regresa un nuevo formulario del candidato a
            ser llenado con los campos de DPI, Municipio y Departamento llenados por defecto.
            (Los campos de Municipio y Departamento se llenan utilizando la información de 
            los últimos 4 dígitos del DPI)
        """
        self.Eliminar_campos_vacios()
        # Verificación de correcta sintaxis del DPI
        dpi_search = self.dpi_search
        if not dpi_search or not EvaluateDPI(dpi_search):
            return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Formato inválido',
                    'message'   : 'Ingrese un formato de DPI válido.',
                }
            }
        # Verificación de los últimos 4 dígitos del DPI
        municipio = self.env['municipio'].search([('codigo', '=', dpi_search[-4:])], limit=1)
        if not municipio:
            return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Formato inválido',
                    'message'   : 'Los últimos 4 dígitos del DPI no corresponden a ningún municipio registrado.',
                }
            }
        # Búsqueda de candidato verificando su existencia a partir de su DPI
        view_id     = self.env.ref('Habilitacion_contratistas.view_candidato_form').id
        candidato   = self.env['candidato'].search([('dpi', '=', dpi_search)])
        if candidato:
            if candidato.estado == 'activo':
                return {
                    'type'      : 'ir.actions.act_window',
                    'name'      : 'Candidato',
                    'res_model' : 'candidato',
                    'res_id'    :  candidato.id,
                    'view_id'   :  view_id,
                    'view_mode' : 'form',
                    'target'    : 'new',
                }
            return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Búsqueda denegada',
                    'message'   : 'El candidato a buscar no se puede solicitar. Comuníquese con el gestor para más información.',
                }
            }
        # Candidato no encontrado. Regresando un form para el nuevo candidato.
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Formulario del Modelo',
            'res_model' : 'candidato',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'target'    : 'new',
            'context': {
                'default_dpi'               : dpi_search,
                'default_departamento_id'   : municipio.departamento_id.id,
                'default_municipio_id'      : municipio.id,
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Contratista_solicitar_candidato(self):
        """
            Método que cambia el estado de la solicitud actual a "En espera de aprobación y
            enlaza los campos faltantes para completar el formulario de solicitud.
        """
        self.Eliminar_campos_vacios()
        # Verificación de correcta sintaxis del DPI
        dpi_search = self.dpi_search
        if not dpi_search or not EvaluateDPI(dpi_search):
            return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Formato inválido',
                    'message'   : 'Ingrese un formato de DPI válido.',
                }
            }
        # Búsqueda del candidato a partir del DPI buscado
        candidato = self.env['candidato'].search([('dpi', '=', dpi_search)])
        if candidato:
            if candidato.estado == 'activo':
                # El candidato existe y esta habilitado para su contratación
                view_id = self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv').id
                estado  = self.env['solicitud.estado'].search([('id', '=', 1)])    
                self.write({
                    'estado'        : estado.id,
                    'path_folder'   : document_api.create_new_folder_request(
                                            datetime.now().year, 
                                            datetime.now().month, 
                                            datetime.now().day,
                                            'SOLI'+str(self.id)+'-'+ dpi_search
                                        ),
                })
                return {
                    'type'      : 'ir.actions.act_window',
                    'name'      : 'Documento de validación',
                    'res_model' : 'documento',
                    'view_mode' : 'form',
                    'target'    : 'current',
                    'view_id'   :  view_id,
                    'context': {
                        'default_estado'        : estado.id,
                        'default_solicitud_id'  : self.id
                    }
                } 
            else:
                # El candidato existe pero no está habilitado para su contratación
                return {
                    'type'  : 'ir.actions.client',
                    'tag'   : 'display_notification',
                    'params': {
                        'sticky'    :  False,
                        'title'     : 'Registro de candidato no válido',
                        'message'   : 'El candidato ya ha sido ingresado a solicitud o existe alguna restricción con él. Comuníquese con el gestor para más información.',
                    }
                }
        # El candidato no existe
        return {
                'type'  : 'ir.actions.client',
                'tag'   : 'display_notification',
                'params': {
                    'sticky'    :  False,
                    'title'     : 'Candidato inexistente',
                    'message'   : 'Verifique el número de DPI o intente ingresar el candidato.',
                }
            }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Gestor_aprobar(self):
        """
            Método que cambia el estado actual de la solicitud desde la
            aprobación del candidato a esperando la prueba de probidad.
        """
        self.estado = self.env['solicitud.estado'].search([('id', '=', 2)]).id
        return {
            'type'  : 'ir.actions.client',
            'tag'   : 'display_notification',
            'params': {
                'sticky'    :  False,
                'title'     : 'Candidato aprobado',
                'message'   : 'El candidato ha sido aprobado con éxito.',
            }
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Probidad_programar(self):
        """
            Método que abre un form que permite seleccionar la fecha en la cual
            se programará la prueba de probidad
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_probidad_programar').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Programar prueba de probidad',
            'res_model' : 'solicitud',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'res_id'    :  self.id,
            'target'    : 'new',
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Generico_aprobar_con_documento(self):
        """
            Método que abre un form para poder ingresar documentos que evidencien
            la aprobacion a la siguiente fase de la solicitud
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento_aprobar').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Documentos de validación',
            'res_model' : 'documento',
            'view_mode' : 'form',
            'target'    : 'current',
            'view_id'   : view_id,
            'context'   : {
                'default_estado'        : self.estado,
                'default_solicitud_id'  : self.id
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Generico_aprobar_con_documento(self):
        """
            Método que abre un form para poder ingresar documentos que evidencien
            la negación a la siguiente fase de la solicitud
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_subir_documento_denegar').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Documento de denegación',
            'res_model' : 'documento',
            'view_mode' : 'form',
            'target'    : 'current',
            'view_id'   :  view_id,
            'context'   : {
                'default_estado'        : self.estado,
                'default_solicitud_id'  : self.id
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------