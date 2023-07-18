from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
from .verificacion import *
import os
import base64

class Candidato(models.Model):
    _name = 'candidato'
    _description = 'Candidato'
    dpi             = fields.Char(string='DPI', required=True)
    dpi_formatted   = fields.Char(string='DPI', compute='_compute_dpi_format', store=True)
    pasaporte       = fields.Char(string='Pasaporte', size=15)
    usuario         = fields.Char(string='Usuario')
    nombre          = fields.Char(string='Nombre', required=True)
    apellido_1      = fields.Char(string='Primer apellido')
    apellido_2      = fields.Char(string='Segundo apellido')
    email_1         = fields.Char(string='Email 1')
    email_2         = fields.Char(string='Email 2')
    nombre_empresa  = fields.Char(string='Empresa', required=True)
    ocupacion       = fields.Char(string='Ocupacion')
    telefono        = fields.Char(string='Telefono', size=15)
    direccion       = fields.Char(string='Direccion')
    departamento    = fields.Char(string='Departamento')
    municipio       = fields.Char(string='Municipio')
    tipo_sangre     = fields.Char(string='Tipo de sangre')
    emerg_nombre    = fields.Char(string='Contacto de emergencia')
    emerg_telefono  = fields.Char(string='Telefono de emergencia', size=15)
    fecha_nac       = fields.Date(string='Fecha de nacimiento')
    fecha_ingreso   = fields.Date(string='Fecha ingreso')
    fecha_egreso    = fields.Date(string='Fecha egreso')
    fecha_modif     = fields.Date(string='Fecha de actualizacion de datos', readonly=True, default=fields.Datetime.now)
    foto            = fields.Image(string='Fotografia', max_width=500, max_height=500)
    cantidad_hijos  = fields.Integer(string='Cantidad de hijos')
    estado          = fields.Selection([
                        ('activo', 'Activo'),
                        ('autorizacion_solicitada', 'Autorización solicitada'),
                        ('providencia_solicitada', 'Providencia solicitada'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', readonly=True)
    estado_civil    = fields.Selection([
                        ('soltero', 'Soltero'),
                        ('casado', 'Casado'),
                        ('unido', 'Unido'),
                        ('divorciado', 'Divorciado'),
                        ('non', 'No indicado')
                    ], string='Estado civil', default='non', required=True)
    genero          = fields.Selection([
                        ('femenino', 'Femenino'),
                        ('masculino', 'Masculino'),
                        ('non', 'No indicado')
                    ], string='Género', default='non', required=True)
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
                    ], string='Nivel de estudios', default='non', required=True)
    documento_id        = fields.One2many('candidato_documento', 'candidato_id', string='Candidato_documento')
    incidencia_id       = fields.One2many('incidencia', 'candidato_id', string='Incidencias')
    contratista_id      = fields.One2many('contratista', 'candidato_id', string='Contratistas')
    contratista_act     = fields.Many2one('res.users', string='Contratista solicitante', readonly=True)
    contratista_fec     = fields.Datetime(string='Fecha de Solicitud', readonly=True)
    documento_adjunto   = fields.Binary(string='Adjuntar Documento')
    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)', 'El DPI a ingresar ya existe.'),
        ('pasaporte_uniq', 'unique (pasaporte)', 'El pasaporte a ingresar ya existe.'),
        ('usuario_uniq', 'unique (usuario)', 'El usuario a ingresar ya existe.'),
    ]

    @api.depends('dpi')
    def _compute_dpi_format(self):
        for record in self:
            value = record.dpi
            if value and len(value) >= 13:
                formatted_value = '{} {} {}'.format(value[:4], value[4:9], value[9:])
                record.dpi_formatted = formatted_value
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
            if record.dpi and not NumberIs(record.dpi, 13):
                raise ValidationError("El DPI debe contener 13 caracteres y solo dígitos numéricos.")
            if record.pasaporte and not NumberIsLessThan(record.pasaporte, 15):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")

    #---------- On create/modify -----------
    def write(self, vals):
        vals['fecha_modif'] = datetime.now()
        return super(Candidato, self).write(vals)

    #---------- Busqueda -----------
    @api.model
    def name_search(self, name, args=None, operator='=', limit=100):
        args = args or []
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
            'target': 'new',
            'context': {
                'default_model_id': self._name,
                'default_candidato_id': self.id,
            },
        }
    
    #---------- GESTOR - aprobar/rechazar -----------
    def gestor_aprobar_form(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_gestor_aprobar').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Evidencia para la aprobación',
            'res_model': 'candidato',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'new',
            'view_id': view_id,
            'res_id': self.id,
        }
    def gestor_aprobar_subir(self):
        self.ensure_one()
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/tmp/'
        if not os.path.exists(tmp_folder):
            os.makedirs(tmp_folder)
        #CAMBIAR LA GENERACION DEL NOMBRE
        file_path = os.path.join(tmp_folder, 'tmp.pdf')
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(self.documento_adjunto))
        #CODIGO DE OPENKM
        ruta = "ruta del archivo"
        nuevo_registro= self.env['candidato_documento'].create({
            'candidato_id': self.id,
            'ruta': ruta,
            'estado': 'autorizacion'
        })
        self.write({'estado': 'providencia_solicitada'})
        return {'type': 'ir.actions.act_window_close'}
    def gestor_rechazar(self):
        self.write({'estado': 'activo'})

    #---------- PROVIDENCIA - aprobar/rechazar -----------
    def providencia_aprobar_form(self):
        self.ensure_one()
        view_id = self.env.ref('Habilitacion_contratistas.view_providencia_aprobar').id
        if not view_id:
            raise ValidationError("Vista no encontrada. Comuníquese con el administrador.")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Evidencia para la aprobación',
            'res_model': 'candidato',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'new',
            'view_id': view_id,
            'res_id': self.id,
        }
    def providencia_aprobar_subir(self):
        self.ensure_one()
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/tmp/'
        if not os.path.exists(tmp_folder):
            os.makedirs(tmp_folder)
        #CAMBIAR LA GENERACION DEL NOMBRE
        file_path = os.path.join(tmp_folder, 'tmp.pdf')
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(self.documento_adjunto))
        #CODIGO DE OPENKM
        ruta = "ruta del archivo"
        nuevo_registro= self.env['candidato_documento'].create({
            'candidato_id': self.id,
            'ruta': ruta,
            'estado': 'providencia'
        })
        self.write({'estado': 'activo'})
        return {'type': 'ir.actions.act_window_close'}
    def providencia_rechazar(self):
        self.write({'estado': 'activo'})