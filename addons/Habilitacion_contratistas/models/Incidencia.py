from datetime import datetime
from odoo import models, fields, api
from odoo.exceptions import ValidationError
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Incidencia(models.Model):
    _name               = 'candidato.incidencia'
    _description        = 'Incidencias cometidas por el candidato'
    autor               = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    candidato           = fields.Many2one('candidato', 'Candidato', readonly=True)
    estado              = fields.Many2one('candidato.incidencia.estado', readonly=True)
    proceso             = fields.Many2one('proceso', string='Proceso asociado a la incidencia')
    documentos          = fields.One2many('candidato.incidencia.documento', 'incidencia', string='Documentos')
    fases               = fields.One2many('candidato.incidencia.fases', 'incidencia')
    path_folder         = fields.Char(string='Path Folder', readonly=True)
    razon_motivo        = fields.Char(string='Razon o motivo del inicio de la incidencia', required=True, size = 800)
    fecha_creacion      = fields.Datetime(string='Fecha de Creación', readonly=True, default=fields.Datetime.now)
    tipo_penalizacion   = fields.Selection([
                                ('amonestar', 'Amonestación'), 
                                ('baja', 'Dar de baja')
                            ], string='Tipo de penalización', default='baja', required=True)
    fecha_alta          = fields.Date(string='Fecha de alta')
    tiempo_penalizacion = fields.Selection([
                                    ('definido', 'Definido'), 
                                    ('indefinido', 'Indefinido')
                                ], string='Tiempo de Penalización', default='indefinido', required=True)
    tiempo_fecha_penal  = fields.Char(string='Fecha de alta', compute='_compute_tiempo_fecha_penal')
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('tiempo_penalizacion', 'fecha_alta')
    def _compute_tiempo_fecha_penal(self):
        """
            Método llamado para mostrar en el listado de incidencias "indefinido" o la fecha si es que
            esta definida la fecha de alta
        """
        for incidencia in self:
            tiempo_penalizacion = incidencia.tiempo_penalizacion
            if tiempo_penalizacion == 'definido':
                incidencia.tiempo_fecha_penal = incidencia.fecha_alta
            else:
                # Obtiene el texto que actualmente tiene la variable tiempo_penalización (texto, no valor)
                tiempo_display_name = dict(incidencia.fields_get(allfields=['tiempo_penalizacion'])['tiempo_penalizacion']['selection']).get(incidencia.tiempo_penalizacion)
                incidencia.tiempo_fecha_penal = tiempo_display_name
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def filter_by_process(self):
        tree_id = self.env.ref("Habilitacion_contratistas.view_incidencia_aprobar_tree")
        form_id = self.env.ref("Habilitacion_contratistas.view_incidencia_aprobar_form")
        proceso_codigo = self.env.user.proceso.codigo
        return {
            'type': 'ir.actions.act_window',
            'name': 'Autorizar incidencias',
            'view_mode': 'tree,form',
            'res_model': 'candidato.incidencia',
            'domain': [
                ('estado.codigo','=','verificarGestor'),
                ('proceso.codigo','=',proceso_codigo)
                ],
            # if you don't want to specify form for example
            # (False, 'form') just pass False 
            'views': [(tree_id.id, 'tree'), (form_id.id, 'form')],
            'target': 'current',
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def create(self, values):
        """
            Método sobreescrito (@override) que es llamado siempre que se cree un nuevo registro en el
            modelo de Incidencia, aqui se verifica quien ha enviado la incidencia.
        """ 
        incidencia      = super(Incidencia, self).create(values)
        incidencia_fase = self.env['candidato.incidencia.fases'].create({
                            'estado'        : self.env['candidato.incidencia.estado'].search([('codigo', '=', 'crear')]).id,
                            'fecha_inicio'  : datetime.now(),
                            'incidencia'    : incidencia.id,
                            'autor'         : self.env.user.id
                        })
        # Verifica si el que ha enviado la incidencia es CESEGUA
        if self.env.user.has_group('Habilitacion_contratistas.group_cesegua') or self.env.user.has_group('Habilitacion_contratistas.group_administrador'):
            # Termina el registro de  la fase actual
            incidencia_fase.fecha_fin   = datetime.now()
            # Inicia el registro para la siguiente fase
            estado      = self.env['candidato.incidencia.estado'].search([('codigo', '=', 'verificarGestor')])
            incidencia.write({
                'estado': estado.id
            })
            self.env['candidato.incidencia.fases'].create({
                'estado'        : estado.id,
                'fecha_inicio'  : datetime.now(),
                'incidencia'    : incidencia.id,
            })
        return incidencia
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def write(self, vals):
        # Verifica si se ha definido una fecha limite de penalización, y si es asi que esta fecha
        # sea menor que la actua
        if vals.get('tiempo_penalizacion') == 'definido':
            if not vals.get('fecha_alta'):
                raise ValidationError('Dado que la penalización es definida, se debe especificar una fecha máxima para la misma.')
            else:
                fecha_alta = datetime.strptime(vals.get('fecha_alta'), '%Y-%m-%d')
                if fecha_alta <= datetime.now():
                    raise ValidationError('La fecha para finalizar la penalización debe de ser posterior a la fecha actual.')
        return super(Incidencia, self).write(vals)
        
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_subir_documentacion(self):
        """
            Método que muestra un formulario para subir la documentacion
            necesaria para proceguir con la incidencia
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_documento').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir la documentacion necesaria',
            'res_model' : 'candidato.incidencia.documento',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'context'   : {
                'default_estado'    : self.estado.id,
                'default_incidencia' : self.id
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_gestor_subir_documentacion(self):
        """
            Método que muestra un formulario para subir la documentacion
            necesaria para iniciar la incidencia del lado del gestor
        """
        self.proceso    = self.env.user.proceso.id
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_documento_gestor').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Subir la documentacion necesaria',
            'res_model' : 'candidato.incidencia.documento',
            'view_mode' : 'form',
            'view_id'   :  view_id,
            'target'    : 'current',
            'context'   : {
                'default_estado'        : self.estado.id,
                'default_incidencia'    : self.id,
                'default_descripcion'   : 'Formulario de baja'
            }
        } 
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Cambiar_a_siguiente_fase(self, codigo):
        # Termina el registro de  la fase actual
        incidencia_fase = self.fases.filtered(lambda fase: fase.estado == self.estado)
        incidencia_fase.fecha_fin   = datetime.now()
        incidencia_fase.autor       = self.env.user.id
        # Inicia el registro para la siguiente fase
        estado      = self.env['candidato.incidencia.estado'].search([('codigo', '=', codigo)])
        self.estado = estado.id
        self.env['candidato.incidencia.fases'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'incidencia'    : self.id,
        })
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Rechazar_solicitud(self):
        # Termina el registro de  la fase actual
        incidencia_fase = self.fases.filtered(lambda fase: fase.estado == self.estado)
        incidencia_fase.fecha_fin   = datetime.now()
        incidencia_fase.autor       = self.env.user.id
        # Inicia el registro para la siguiente fase
        estado      = self.env['candidato.incidencia.estado'].search([('codigo', '=', 'rechazo')])
        self.estado = estado.id
        self.env['candidato.incidencia.fases'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'incidencia'    : self.id,
            'fecha_fin'     : datetime.now(),
            'autor'         : self.env.user.id,
        })
        # Modificar el estado de candidato y aplicar el tiempo de espera para aplicar
        # a su siguiente proceso
        if self.tiempo_penalizacion == 'definido':
            self.candidato.fecha_hold = self.fecha_alta
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Finalizar_solicitud(self):
        # Termina el registro de  la fase actual
        incidencia_fase = self.fases.filtered(lambda fase: fase.estado == self.estado)
        incidencia_fase.fecha_fin   = datetime.now()
        incidencia_fase.autor       = self.env.user.id
        # Inicia el registro para la siguiente fase
        estado      = self.env['candidato.incidencia.estado'].search([('codigo', '=', 'aprobar')])
        self.estado = estado.id
        self.env['candidato.incidencia.fases'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'incidencia'    : self.id,
            'fecha_fin'     : datetime.now(),
            'autor'         : self.env.user.id,
        })
        # Modificar el estado de candidato y aplicar el tiempo de espera para aplicar
        # a su siguiente proceso
        if self.tiempo_penalizacion == 'definido':
            self.candidato.fecha_hold = self.fecha_alta