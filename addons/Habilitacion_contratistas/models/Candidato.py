from ..code.Verificacion import EmailCorrect, NumberIs, NumberIsLessThan
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Candidato(models.Model):
    """
        Modelo para representar los datos del candidato al cual se realizará
        el proceso de solicitud
    """
    _name           = 'candidato'
    _description    = 'Candidato'
    departamento    = fields.Many2one('departamento', 'Departamento', required=True, help='Departamento.')
    departamento_ex = fields.Many2one('departamento', string='Departamento de origen')
    empresa         = fields.Many2one('res.company', string='Empresa', help='Empresa solicitante.')
    municipio       = fields.Many2one('departamento.municipio', 'Municipio', required=True, help='Municipio o provincia (Seleccionar primero un departamento).')
    municipio_ex    = fields.Many2one('departamento.municipio', string='Municipio o provincia de origen')
    proceso         = fields.Many2one('proceso', string='Proceso')
    incidencias     = fields.One2many('candidato.incidencia', 'candidato', string='Incidencias')
    solicitudes     = fields.One2many('solicitud', 'candidato', string='Solicitudes')
    apellido_1      = fields.Char(string='Primer apellido', help='Primer apellido del candidato.')
    apellido_2      = fields.Char(string='Segundo apellido', help='Segundo apellido del candidato.')
    direccion       = fields.Char(string='Dirección', help='Dirección actual del candidato.')
    dpi             = fields.Char(string='DPI', required=True, help='DPI del candidato.')
    dpi_formatted   = fields.Char(string='DPI', compute='_compute_dpi_format', store=True, help='DPI del candidato.')
    dpi_search      = fields.Char(string='DPI', help='DPI del candidato.')
    email_1         = fields.Char(string='Email 1', help='Email principal del candidato.')
    email_2         = fields.Char(string='Email 2', help='Email secundario del candidato.')
    emerg_nombre    = fields.Char(string='Contacto de emergencia', help='Nombre del contacto de emergencia.')
    emerg_telefono  = fields.Char(string='Teléfono de emergencia', help='Teléfono de emergencia.')
    nombre          = fields.Char(string='Nombre', required=True, help='Nombre del candidato.')
    ocupacion       = fields.Char(string='Ocupación', help='Ocupación actual del candidato.')
    pasaporte       = fields.Char(string='Pasaporte', help='Pasaporte del candidato.')
    telefono        = fields.Char(string='Télefono', help='Teléfono del candidato.')
    usuario         = fields.Char(string='Usuario', help='Usuario asociado al candidato.')
    fecha_egreso    = fields.Date(string='Fecha egreso', help='Fecha de egreso de solicitud.')
    fecha_ingreso   = fields.Date(string='Fecha ingreso', help='Fecha de ingreso de solicitud.')
    fecha_hold      = fields.Date(string='Fecha de finalización de espera por proceso rechazado', readonly=True, help='Fecha en la cual el candidato puede volver a intentar un proceso de reclutamiento.')
    fecha_modif     = fields.Date(string='Fecha de actualización de datos', readonly=True, help='Fecha de modificación de datos del candidato.')
    fecha_nac       = fields.Date(string='Fecha de nacimiento', required=True, help='Fecha de nacimiento del candidato.')
    foto            = fields.Image(string='Fotografia', max_width=500, max_height=500, help='Foto más reciente del candidato.')
    cantidad_hijos  = fields.Integer(string='Cantidad de hijos', help='Cantidad de hijos del candidato.')
    contratado      = fields.Boolean(string='Candidato contratado', default=False, help='Señala si el candidato ha sido contratado y se encuentra laborando.')
    estado          = fields.Selection([
                        ('hold', 'Hold'),
                        ('activo', 'Activo'),
                        ('contratado', 'Contratado'),
                        ('en_proceso', 'En proceso'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', readonly=True, required=True, help='Estado actual del candidato.')
    estado_civil    = fields.Selection([
                        ('soltero', 'Soltero'),
                        ('casado', 'Casado'),
                        ('unido', 'Unido'),
                        ('non', 'No indicado')
                    ], string='Estado civil', default='non', required=True, help='Estado civil del candidato.')
    genero          = fields.Selection([
                        ('femenino', 'Femenino'),
                        ('masculino', 'Masculino'),
                        ('non', 'No indicado')
                    ], string='Género', default='non', required=True, help='Género del candidato.')
    nivel_estudio   = fields.Selection([
                        ('ninguno', 'Ninguno'),
                        ('primaria', 'Primaria'),
                        ('secundaria', 'Secundaria'),
                        ('bachdiv', 'Bachillerato/Diversificado'),
                        ('diplomado', 'Diplomado'),
                        ('universitario', 'Universitario'),
                        ('maestria', 'Maestria'),
                        ('doctorado', 'Doctorado'),
                        ('non', 'No indicado')
                    ], string='Nivel de estudios', default='non', required=True, help='Nivel de estudio del candidato.')
    tipo_sangre     = fields.Selection([
                        ('ap', 'A+'),
                        ('an', 'A-'),
                        ('bp', 'B+'),
                        ('bn', 'B-'),
                        ('abp', 'AB+'),
                        ('abn', 'AB-'),
                        ('op', 'O+'),
                        ('on', 'O-'),
                        ('non', 'No indicado')
                    ], string='Tipo de sangre', default='non', required=True, help='Tipo de sangre del candidato.')
    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)', 'El DPI a ingresar ya existe.'),
        ('pasaporte_uniq', 'unique (pasaporte)', 'El pasaporte a ingresar ya existe.'),
        ('usuario_uniq', 'unique (usuario)', 'El usuario a ingresar ya existe.'),
    ]
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def filter_by_process(self):
        tree_id = self.env.ref("Habilitacion_contratistas.view_candidato_ver_todos")
        form_id = self.env.ref("Habilitacion_contratistas.view_candidato_form")
        proceso_codigo = self.env.user.proceso.codigo
        return {
            'type': 'ir.actions.act_window',
            'name': 'Ver Contratados',
            'view_mode': 'tree,form',
            'res_model': 'candidato',
            'domain': [
                ('contratado','=',True),
                ('proceso.codigo','=',proceso_codigo)
                ],
            'views': [(tree_id.id, 'tree'), (form_id.id, 'form')],
            'target': 'current',
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('dpi')
    def _compute_dpi_format(self):
        """
            Método que obtiene el DPI ingresado y lo formatea de la siguiente forma:
            XXXXXXXXXXXXX = XXXX XXXXX XXXX
        """
        for record in self:
            value = record.dpi
            if value and len(value) >= 13:
                record.dpi_formatted = '{} {} {}'.format(value[:4], value[4:9], value[9:])
            else:
                record.dpi_formatted = value
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.constrains('email_1', 'email_2')
    def _check_correo_format(self):
        """
            Método que verifica que el email tenga la siguiente estructura:
            XXXX@XXXX.XXXX
        """
        for candidato in self:
            if candidato.email_1 and not EmailCorrect(candidato.email_1):
                    raise ValidationError("El email 1 no tiene un formato válido.")
            if candidato.email_2 and not EmailCorrect(candidato.email_2):
                    raise ValidationError("El email 2 no tiene un formato válido.")
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.constrains('dpi', 'pasaporte')
    def _validate_dpi(self):
        """
            Método que evalua que el DPI contenga 13 dígitos y que los últimos
            4 digitos pertenezcan al código de algún departamento existente.
            Verifica tambien que el pasaporte (si existe) tenga 15 dígitos.
        """
        for record in self:
            if record.dpi:
                if not NumberIs(record.dpi, 13):
                    raise ValidationError("El DPI debe contener 13 caracteres y solo dígitos numéricos.")
                # Busca un municipio que tenga en su codigo los últimos 4 digitos del dpi ingresado
                municipio = self.env['departamento.municipio'].search([('codigo', '=', record.dpi[-4:])], limit=1)
                if not municipio:
                    raise ValidationError('No se encontró un municipio con el código correspondiente a los últimos 4 dígitos del DPI.')
            if record.pasaporte and not NumberIsLessThan(record.pasaporte, 15):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def create(self, values):
        """
            Método sobreescrito (@override) que es llamad siempre que se cree un nuevo registro en el
            modelo de Candidato, aqui se ingresa el municipio_ex y depertamento_ex para que sean
            inmutables
        """
        candidato = super(Candidato, self).create(values)
        # Asigna el municipio y departamento a partir de los ultimos 4 digitos del DPI
        municipio = self.env['departamento.municipio'].search([('codigo', '=', candidato.dpi[-4:])], limit=1)
        candidato.municipio_ex      = municipio.id
        candidato.departamento_ex   = municipio.departamento.id
        estado = self.env['solicitud.estado'].search([('codigo', '=', 'creado')])
        
        solicitud = self.env['solicitud'].create( { 
            'candidato'         : candidato.id,
            'dpi_search'        : candidato.dpi,
            'fecha_solicitud'   : datetime.now(),
            'estado'            : estado.id,
            'fecha_fin_solic'   : datetime.now()
         })
        # El candidato existe y esta habilitado para su contratación
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'solicitud'     : solicitud.id,
            'fecha_fin'     : datetime.now(),
            'autor'         : self.env.user.id,
        })
        return candidato
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def name_get(self):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo Candidato (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        for candidato in self:
            # Recorre cada registro y lo indexa en la salida en formato dpi - nombre - apellido
            name = f"{candidato.dpi_formatted or ''} - {candidato.nombre or ''} {candidato.apellido_1 or ''} {candidato.apellido_2 or ''}"
            result.append((candidato.id, name))
        return result
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def name_search(self, name, args=[], operator='=', limit=100):
        """
            Método sobreescrito (@override) que obtiene una tupla con el tipo de modelo 
            y el id del registro (candidato, N) cuando se utiliza la búsqueda de candidato
            y en lugar de esto, regresa un nombre asignado en getFullName()
        """
        recs = self.browse()
        # Busca entre los candidatos aquellos con DPI igual al buscado
        if not recs:
            recs = self.search([('dpi', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('dpi_formatted', operator, name)] + args, limit=limit)
        return recs.getFullName(name)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def write(self, vals):
        """
            Método sobreescrito (@override) que se ejecuta cada vez que se 
            actualiza un registro de tipo Candidato, este método se está modificando
            para que al actualizar el modelo Candidato cree un nuevo registro en 
            el modelo Candidato Historico
        """
        # Escribe los cambios de Candidato
        res = super(Candidato, self).write(vals)
        # Obtiene la solicitud actual del candidato (si es que existe)
        solicitud_actual = self.solicitudes.filtered(
            lambda solicitud: solicitud.estado.codigo not in ['rechazo', 'final', 'busqueda', 'creado']
        )
        if solicitud_actual:
            # Llama el método para crear el registro de tipo Candidato historico
            solicitud_actual._compute_candidato_hist()
        return res
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def getFullName(self, name):
        """
            Método para obtener la información de un candidato a partir de su DPI 
            formateada con dpi - nombre - apellido 
        """
        result = []
        # Regresa un candidato cuyo nombre sea igual al indicado y lo regresa
        for candidato in self:
            if candidato.dpi == name:
                name = f"{candidato.dpi_formatted or ''} - {candidato.nombre or ''} {candidato.apellido_1 or ''} {candidato.apellido_2 or ''}"
                result.append((candidato.id, name))
                break
        return result
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_iniciar_form(self):
        """
            Método encargado de abrir un form para crear una nueva incidencia 
            realizada por CESEGUA.
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_iniciar_form').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Crear incidencia',
            'res_model' : 'candidato.incidencia',
            'view_mode' : 'form',
            'view_type' : 'form',
            'view_id'   :  view_id,
            'target'    : 'new',
            'context'   : {
                'default_candidato' : self.id,
                'default_proceso'   : self.proceso.id
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_solicitar_form(self):
        """
            Método encargado de abrir un form para crear una nueva solicitud de
            incidencia realizada por el contratista o el gestor.
        """
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_solicitar_form').id
        return {
            'type'      : 'ir.actions.act_window',
            'name'      : 'Crear incidencia',
            'res_model' : 'candidato.incidencia',
            'view_mode' : 'form',
            'view_type' : 'form',
            'view_id'   :  view_id,
            'target'    : 'current',
            'context'   : {
                'default_candidato' : self.id,
            },
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_alta_lista_negra(self):
        self.estado = 'activo'
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Incidencia_alta_hold(self):
        self.estado = 'activo'
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Contratista_solicitar_candidato(self):
        estado = self.env['solicitud.estado'].search([('codigo', '=', 'busqueda')])
        
        solicitud = self.env['solicitud'].create( { 
            'candidato'         : self.id,
            'dpi_search'        : self.dpi,
            'proceso'           : self.proceso.id,
            'fecha_solicitud'   : datetime.now(),
            'estado'            : estado.id
         })
        # El candidato existe y esta habilitado para su contratación
        self.env['solicitud.tiempos'].create({
            'estado'        : estado.id,
            'fecha_inicio'  : datetime.now(),
            'solicitud'     : solicitud.id,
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
                'default_solicitud'     : solicitud.id,
                'default_candidato'     : self.id,
                'default_descripcion'   : 'Documentos personales'
            }
        } 
