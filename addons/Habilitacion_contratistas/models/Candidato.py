from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
from ..code.verificacion import *

class Candidato(models.Model):
    _name           = 'candidato'
    _description    = 'Modelo del candidato'
    municipio_id    = fields.Many2one('municipio', 'Municipio', required=True, help='Municipio o provincia de origen (Seleccionar primero un departamento).')
    departamento_id = fields.Many2one('departamento', 'Departamento', required=True, help='Departamento de origen.')
    company_id      = fields.Many2one('res.company', string='Compañía', help='Compañia asociada al candidato.')
    solicitud_id    = fields.One2many('solicitud', 'candidato_id', string='Solicitudes')
    incidencia_id   = fields.One2many('incidencia', 'candidato_id', string='Incidencias')
    dpi             = fields.Char(string='DPI', required=True, help='DPI del candidato.')
    dpi_search      = fields.Char(string='DPI', help='DPI del candidato.')
    dpi_formatted   = fields.Char(string='DPI', compute='_compute_dpi_format', store=True, help='DPI del candidato.')
    nombre          = fields.Char(string='Nombre', required=True, help='Nombre del candidato.')
    usuario         = fields.Char(string='Usuario', help='Usuario asociado al candidato.')
    apellido_1      = fields.Char(string='Primer apellido', help='Primer apellido del candidato.')
    apellido_2      = fields.Char(string='Segundo apellido', help='Segundo apellido del candidato.')
    email_1         = fields.Char(string='Email 1', help='Email principal del candidato.')
    email_2         = fields.Char(string='Email 2', help='Email secundario del candidato.')
    telefono        = fields.Char(string='Télefono', help='Teléfono del candidato.')
    pasaporte       = fields.Char(string='Pasaporte', help='Pasaporte del candidato.')
    ocupacion       = fields.Char(string='Ocupación', help='Ocupación actual del candidato.')
    direccion       = fields.Char(string='Dirección', help='Dirección actual del candidato.')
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
    emerg_nombre    = fields.Char(string='Contacto de emergencia', help='Nombre del contacto de emergencia.')
    emerg_telefono  = fields.Char(string='Teléfono de emergencia', help='Teléfono de emergencia.')
    fecha_nac       = fields.Date(string='Fecha de nacimiento', required=True, help='Fecha de nacimiento del candidato.')
    fecha_ingreso   = fields.Date(string='Fecha ingreso', help='Fecha de ingreso de solicitud.')
    fecha_egreso    = fields.Date(string='Fecha egreso', help='Fecha de egreso de solicitud.')
    fecha_modif     = fields.Date(string='Fecha de actualización de datos', readonly=True, help='Fecha de modificación de datos del candidato.')
    foto            = fields.Image(string='Fotografia', max_width=500, max_height=500, help='Foto más reciente del candidato.')
    cantidad_hijos  = fields.Integer(string='Cantidad de hijos', help='Cantidad de hijos del candidato.')
    estado          = fields.Selection([
                        ('activo', 'Activo'),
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
    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)', 'El DPI a ingresar ya existe.'),
        ('pasaporte_uniq', 'unique (pasaporte)', 'El pasaporte a ingresar ya existe.'),
        ('usuario_uniq', 'unique (usuario)', 'El usuario a ingresar ya existe.'),
    ]

    #---------- Incidencia -----------
    def action_crear_incidencia(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_form').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Crear incidencia',
            'res_model': 'incidencia',
            'view_mode': 'form',
            'view_type': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_model_id': self._name,
                'default_candidato_id': self.id,
                'default_is_incidente': True
            },
        }
    def action_dar_de_alta_form(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_incidencia_form_alta').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': '¿Esta seguro de dar de atla a este candidato?',
            'res_model': 'incidencia',
            'view_mode': 'form',
            'view_type': 'form',
            'view_id': view_id,
            'target': 'new',
            'context': {
                'default_model_id': self._name,
                'default_candidato_id': self.id,
                'default_is_incidente': False
            }
        }
    
    @api.depends('dpi')
    def _compute_dpi_format(self):
        for record in self:
            value = record.dpi
            if value and len(value) >= 13:
                record.dpi_formatted = '{} {} {}'.format(value[:4], value[4:9], value[9:])
            else:
                record.dpi_formatted = value

    #---------- Verificaciones -----------
    @api.constrains('email_1', 'email_2')
    def _check_correo_format(self):
        for candidato in self:
            if candidato.email_1 and not EmailCorrect(candidato.email_1):
                    raise ValidationError("El email 1 no tiene un formato válido.")
            if candidato.email_2 and not EmailCorrect(candidato.email_2):
                    raise ValidationError("El email 2 no tiene un formato válido.")
    @api.constrains('dpi', 'pasaporte')
    def _validate_dpi(self):
        for record in self:
            if record.dpi:
                if not NumberIs(record.dpi, 13):
                    raise ValidationError("El DPI debe contener 13 caracteres y solo dígitos numéricos.")
                if record.municipio_id:
                    if record.dpi[-4:] != record.municipio_id.codigo:
                        raise ValidationError('Los últimos 4 dígitos del DPI deben coincidir con el código del municipio.')
                else:
                    municipio = self.env['municipio'].search([('codigo', '=', record.dpi[-4:])], limit=1)
                    if municipio:
                        record.municipio_id = municipio.id
                        record.departamento_id = municipio.departamento_id.id
                    else:
                        raise ValidationError('No se encontró un municipio con el código correspondiente a los últimos 4 dígitos del DPI.')
            if record.pasaporte and not NumberIsLessThan(record.pasaporte, 15):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")
            

    #---------- Busqueda -----------
    @api.model
    def name_search(self, name, args=[], operator='=', limit=100):
        recs = self.browse()
        if not recs:
            recs = self.search([('dpi', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('dpi_formatted', operator, name)] + args, limit=limit)
        return recs.getFullName(name)
    def getFullName(self, name):
        result = []
        for candidato in self:
            if candidato.dpi == name:
                name = f"{candidato.dpi_formatted or ''} - {candidato.nombre or ''} {candidato.apellido_1 or ''} {candidato.apellido_2 or ''}"
                result.append((candidato.id, name))
        return result
    @api.model
    def name_get(self):
        result = []
        for candidato in self:
            name = f"{candidato.dpi_formatted or ''} - {candidato.nombre or ''} {candidato.apellido_1 or ''} {candidato.apellido_2 or ''}"
            result.append((candidato.id, name))
        return result
    

class Incidencia(models.Model):
    _name = 'incidencia'
    _description = 'Incidencias registradas al candidato'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    autor               = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    fec_creacion        = fields.Datetime(string='Fecha de Creación', readonly=True, default=fields.Datetime.now)
    is_incidente        = fields.Boolean(string='Es incidente', required=True, default=True)
    razon               = fields.Char(string='Razón', required=True)
    detalle             = fields.Text(string='Detalle', required=True)
    fec_penalizacion    = fields.Date(string='Fecha de alta')
    tiempo_penalizacion = fields.Selection([
                            ('definido', 'Definido'), 
                            ('indefinido', 'Indefinido')
                        ], string='Tiempo de Penalización', required=True)
    tiempo_fecha_penalizacion = fields.Char(string='Fecha de alta', compute='_compute_tiempo_fecha_penalizacion')

    
    #--------- Creacion de incidencia --------
    @api.model
    def create(self, values):
        if values['is_incidente']:
            if values.get('tiempo_penalizacion') == 'definido' and not values.get('fec_penalizacion'):
                raise ValidationError('Dado que la penalización es definida, se debe especificar una fecha máxima para la misma.')
            elif values.get('fec_penalizacion'):
                fec_penalizacion = datetime.strptime(values.get('fec_penalizacion'), '%Y-%m-%d')
                if fec_penalizacion <= datetime.now():
                    raise ValidationError('La fecha para finalizar la penalización debe de ser posterior a la fecha actual.')
        else:
            values['razon'] = 'Dado de alta'
            values['tiempo_penalizacion'] = 'definido'
            values['fec_penalizacion'] = datetime.now().strftime('%Y-%m-%d')
        incidencia = super(Incidencia, self).create(values)
        candidato = incidencia.candidato_id
        if candidato:
            if values['is_incidente']:
                solicitud = candidato.solicitud_id.filtered(lambda solicitud: solicitud.estado != 'finalizada' or solicitud.estado != 'rechazada')
                if solicitud:
                    solicitud.estado = 'rechazada'
                    solicitud.fecha_fin_solic = datetime.now()
                candidato.estado = 'lista_negra'
            else:
                candidato.estado = 'activo'
            candidato.fecha_modif = datetime.now()
        return incidencia
    
    #--------- Mostrar tiempo de incidencia --------
    @api.depends('tiempo_penalizacion', 'fec_penalizacion')
    def _compute_tiempo_fecha_penalizacion(self):
        for incidencia in self:
            tiempo_penalizacion = incidencia.tiempo_penalizacion
            if tiempo_penalizacion == 'definido':
                incidencia.tiempo_fecha_penalizacion = incidencia.fec_penalizacion
            else:
                tiempo_display_name = dict(incidencia.fields_get(allfields=['tiempo_penalizacion'])['tiempo_penalizacion']['selection']).get(incidencia.tiempo_penalizacion)
                incidencia.tiempo_fecha_penalizacion = tiempo_display_name