from ..code.OKMDocuments import OkmDocument
from ..code.Verificacion import NumberIs
from datetime import datetime, timedelta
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
    candidato       = fields.Many2one('candidato', 'Candidato')
    contratista     = fields.Many2one('res.users', 'Contratista')
    proceso         = fields.Many2one('proceso', string='Proceso', editable=True)
    estado          = fields.Many2one('solicitud.estado', readonly=True)
    candidato_hist  = fields.One2many('candidato.historico', 'solicitud', compute='_compute_candidato_hist', store=True)
    documentos      = fields.One2many('documento', 'solicitud', string='Documentos')
    tiempos         = fields.One2many('solicitud.tiempos', 'solicitud')
    dpi_search      = fields.Char(string='DPI')
    path_folder     = fields.Char(string='Path Folder', readonly=True)
    probidad        = fields.Boolean(string= 'probidad')
    fecha_fin_solic = fields.Datetime(string='Fecha de fin de solicitud', readonly=True)
    fecha_probidad  = fields.Datetime(string='Fecha de prueba probidad')
    fecha_solicitud = fields.Datetime(string='Fecha de solicitud', readonly=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def filter_by_process(self):
        tree_id = self.env.ref("Habilitacion_contratistas.view_gestor_ver_autorizables")
        form_id = self.env.ref("Habilitacion_contratistas.view_solicitud_form")
        proceso_codigo = self.env.user.proceso.codigo
        return {
            'type': 'ir.actions.act_window',
            'name': 'Autorizar candidato',
            'view_mode': 'tree,form',
            'res_model': 'solicitud',
            'domain': [
                ('estado.codigo','=','gestor'),
                ('proceso.codigo','=',proceso_codigo)
                ],
            'views': [(tree_id.id, 'tree'), (form_id.id, 'form')],
            'target': 'current',
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('candidato')
    def _compute_candidato_hist(self):
        if self.candidato:
            candidato_hist = {
                'departamento'      : self.candidato.departamento.id,
                'departamento_ex'   : self.candidato.departamento_ex.id,
                'empresa'           : self.candidato.empresa.id,
                'estado_solicit'    : self.estado.id,
                'municipio'         : self.candidato.municipio.id,
                'municipio_ex'      : self.candidato.municipio_ex.id,
                'apellido_1'        : self.candidato.apellido_1,
                'apellido_2'        : self.candidato.apellido_2,
                'direccion'         : self.candidato.direccion,
                'dpi'               : self.candidato.dpi,
                'dpi_formatted'     : self.candidato.dpi_formatted,
                'dpi_search'        : self.candidato.dpi_search,
                'email_1'           : self.candidato.email_1,
                'email_2'           : self.candidato.email_2,
                'emerg_nombre'      : self.candidato.emerg_nombre,
                'emerg_telefono'    : self.candidato.emerg_telefono,
                'nombre'            : self.candidato.nombre,
                'ocupacion'         : self.candidato.ocupacion,
                'pasaporte'         : self.candidato.pasaporte,
                'telefono'          : self.candidato.telefono,
                'usuario'           : self.candidato.usuario,
                'fecha_egreso'      : self.candidato.fecha_egreso,
                'fecha_ingreso'     : self.candidato.fecha_ingreso,
                'fecha_hold'        : self.candidato.fecha_hold,
                'fecha_modif'       : datetime.now(),
                'fecha_nac'         : self.candidato.fecha_nac,
                'foto'              : self.candidato.foto,
                'cantidad_hijos'    : self.candidato.cantidad_hijos,
                'estado'            : self.candidato.estado,
                'estado_civil'      : self.candidato.estado_civil,
                'genero'            : self.candidato.genero,
                'nivel_estudio'     : self.candidato.nivel_estudio,
                'tipo_sangre'       : self.candidato.tipo_sangre,
            }
            self.candidato_hist = [(0, 0, candidato_hist)]
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def write(self, vals):
        # Verificar si lo que se intenta editar es la fecha programada para la prueba
        # de probidad
        if 'fecha_probidad' in vals:
            fecha = datetime.strptime(vals['fecha_probidad'], '%Y-%m-%d %H:%M:%S') - timedelta(hours=6)
            now = datetime.now()
            if fecha < now:
                raise ValidationError("La fecha programada debe ser mayor a la fecha actual.")
            if fecha.date() == now.date() and fecha.time() < now.time():
                raise ValidationError("La hora programada debe de ser posterior a la actual.")
            # Pasar del estado actual a Probidad programada
            self.Cambiar_a_siguiente_tiempo('probidad2')
        return super(Solicitud, self).write(vals)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Eliminar_campos_vacios(self):
        """
            Eliminación de registros de solicitudes de candidatos vacios creados en la búsqueda
            de un nuevo candidato por parte del contratista.
        """
        registros_vacios = self.search([('id', '!=', self.id), ('candidato', '=', False)])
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
        if not dpi_search or not NumberIs(dpi_search, 13):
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
        municipio = self.env['departamento.municipio'].search([('codigo', '=', dpi_search[-4:])], limit=1)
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
                'default_departamento'      : municipio.departamento.id,
                'default_departamento_ex'   : municipio.departamento.id,
                'default_municipio'         : municipio.id,
                'default_municipio_ex'      : municipio.id,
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
        if not dpi_search or not NumberIs(dpi_search, 13):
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
                estado = self.env['solicitud.estado'].search([('codigo', '=', 'iniciar')])
                self.write({
                    'candidato'         : candidato,
                    'fecha_solicitud'   : datetime.now(),
                    'contratista'       : self.env.user,
                    'estado'            : estado.id
                })
                self.env['solicitud.tiempos'].create({
                    'estado'        : estado.id,
                    'fecha_inicio'  : datetime.now(),
                    'solicitud'     : self.id,
                })
                return {
                    'type'      : 'ir.actions.act_window',
                    'name'      : 'Documento de validación',
                    'res_model' : 'documento',
                    'view_mode' : 'form',
                    'target'    : 'current',
                    'view_id'   :  self.env.ref('Habilitacion_contratistas.view_subir_dpi_cv').id,
                    'context': {
                        'default_estado'        : estado.id,
                        'default_solicitud'     : self.id,
                        'default_descripcion'   : 'Documentos personales'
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
        # Pasar del estado actual a Probidad por programar
        self.probidad = self.proceso.probidad
        if self.probidad:
            self.Cambiar_a_siguiente_tiempo('probidad1')
        else:
            # self.Cambiar_a_siguiente_tiempo('final')
            self.Finalizar_solicitud()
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
    def Gestor_asignar_proceso(self):
        """
            Método que abre un form que permite seleccionar el proceso en la cual
            se someterá al candidato
        """
        view_id = self.env.ref('Habilitacion_contratistas.solicitud_proceso_view_form').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Asignación de proceso',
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
                'default_estado'    : self.estado.id,
                'default_solicitud' : self.id
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Generico_rechazar_con_documento(self):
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
                'default_estado'    : self.estado.id,
                'default_solicitud' : self.id
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Cambiar_a_siguiente_tiempo(self, codigo):
        # Termina el registro de tiempo de la fase actual
        solicitud_tiempo            = self.tiempos.filtered(lambda tiempo: tiempo.estado == self.estado)
        solicitud_tiempo.fecha_fin  = datetime.now()
        solicitud_tiempo.autor      = self.env.user
        # Inicia el registro del tiempo para la siguiente fase
        estado      = self.env['solicitud.estado'].search([('codigo', '=', codigo)])
        self.estado = estado
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'solicitud'     : self.id,
        })
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Rechazar_solicitud(self):
        # Termina el registro de tiempo de la fase actual
        solicitud_tiempo            = self.tiempos.filtered(lambda tiempo: tiempo.estado == self.estado)
        solicitud_tiempo.fecha_fin  = datetime.now()
        solicitud_tiempo.autor      = self.env.user
        # Inicia el registro del tiempo para la siguiente fase
        estado      = self.env['solicitud.estado'].search([('codigo', '=', 'rechazo')])
        self.estado = estado
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'fecha_fin'     : datetime.now(),
            'solicitud'     : self.id,
            'autor'         : self.env.user.id,
        })
        # Modificar el estado de candidato y aplicar el tiempo de espera para aplicar
        # a su siguiente proceso
        self.candidato.estado = 'hold'
        self.fecha_fin_solic  = datetime.now()
        # Establecer el tiempo de 'hold'
        meses_hold = self.env['ir.config_parameter'].sudo().get_param('Habilitacion_contratistas.meses_hold', default='6')
        self.candidato.fecha_hold = datetime.now() + timedelta(int(meses_hold) * 30)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Finalizar_solicitud(self):
        # Termina el registro de tiempo de la fase actual
        solicitud_tiempo            = self.tiempos.filtered(lambda tiempo: tiempo.estado == self.estado)
        solicitud_tiempo.fecha_fin  = datetime.now()
        solicitud_tiempo.autor      = self.env.user
        # Inicia el registro del tiempo para la siguiente fase
        estado      = self.env['solicitud.estado'].search([('codigo', '=', 'final')])
        self.estado = estado
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'solicitud'     : self.id,
            'fecha_fin'     : datetime.now(),
            'autor'         : self.env.user.id,
        })
        self.candidato.estado       = 'contratado'
        self.candidato.contratado   = True
        self.candidato.proceso      = self.proceso.id
        self.fecha_fin_solic        = datetime.now()
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------