import re
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
import logging
_logger = logging.getLogger(__name__)


class Candidato(models.Model):
    _name = 'contrataciones.candidato'
    _description = 'Candidato para contratación'

    dpi = fields.Char(string='DPI', required=True, size=15)
    pasaporte = fields.Char(string='Pasaporte', size=15)
    empresa = fields.Char(string='Empresa', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    apellido1 = fields.Char(string='Primer apellido')
    apellido2 = fields.Char(string='Segundo apellido')
    foto = fields.Image(string='Fotografia', max_width=500, max_height=500)
    estado = fields.Selection([
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('lista_negra', 'En lista negra')
    ], string='Estado', default='activo', required=True)
    ingreso = fields.Date(string='Fecha ingreso', default=datetime.now())
    egreso = fields.Date(string='Fecha egreso')
    ocupacion = fields.Char(string='Ocupacion')
    fecha_actualizacion = fields.Date(string='Fecha de actualizacion', readonly=True)
    usuario = fields.Char(string='Usuario')
    email1 = fields.Char(string='Email')
    email2 = fields.Char(string='Email 2')
    telefono = fields.Integer(string='Telefono')
    direccion = fields.Char(string='Direccion')
    tipo_sangre = fields.Char(string='Tipo de sangre')
    fecha_nacimiento = fields.Date(string='Fecha de nacimiento')
    departamento = fields.Char(string='Departamento')
    municipio = fields.Char(string='Municipio')
    estadoCivil = fields.Selection([
        ('soltero', 'Soltero'),
        ('casado', 'Casado'),
        ('unido', 'Unido'),
        ('divorciado', 'Divorciado')
    ], string='Estado civil')
    genero = fields.Selection([
        ('femenino', 'Femenino'),
        ('masculino', 'Masculino'),
        ('non', 'No indicado')
    ], string='Género')
    cantidadhijos =fields.Integer(string='Cantidad de hijos')
    nivelestudio = fields.Selection([
        ('ninguno', 'Ninguno'),
        ('primaria', 'Primaria'),
        ('secundaria', 'Secundaria'),
        ('bachdiv', 'Bachillerato/Diversificado'),
        ('diplomado', 'Diplomado'),
        ('universitario', 'Universitario'),
        ('maestria', 'Maestria'),
        ('doctorado', 'Doctorado')
    ], string='Nivel de estudios')
    falta_razon = fields.Char(string='Razon')
    falta_detalle = fields.Text(string='Detalle')
    falta_tiempo = fields.Selection([
        ('indefinido', 'Indefinido'),
        ('definido', 'Definido')
    ], string='Tiempo de penalización', default='indefinido')
    fecha_alta = fields.Date(string='Fecha de alta')
    emergencia_nombre = fields.Char(string='Contacto')
    emergencia_telefono =fields.Integer(string='Numero de telefono')

    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)',
            'El DPI a ingresar ya existe.'),
        ('pasaporte_uniq', 'unique (pasaporte)',
            'El pasaporte a ingresar ya existe.'),
    ]

    @api.constrains('correo')
    def _check_correo_format(self):
        for candidato in self:
            if candidato.email1 or candidato.email2:
                if not re.match(r"[^@]+@[^@]+\.[^@]+", candidato.email1):
                    raise ValidationError("El email 1 no tiene un formato válido.")
                elif not re.match(r"[^@]+@[^@]+\.[^@]+", candidato.email2):
                    raise ValidationError("El email 2 no tiene un formato válido.")
    
    @api.constrains('dpi_pasaporte')
    def _validate_dpi(self):
        for record in self:
            if record.dpi and (len(record.dpi) > 15 or not re.match(r'^[0-9]+$', record.dpi)):
                raise ValidationError("El DPI debe contener 15 caracteres o menos y solo dígitos numéricos.")
            if record.pasaporte and (len(record.pasaporte) > 15 or not re.match(r'^[0-9]+$', record.pasaporte)):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")
               
    @api.model
    def create(self, values):
        values['fecha_actualizacion'] = datetime.now()
        candidato = super(Candidato, self).create(values)
        return candidato

    def write(self, vals):
        vals['fecha_actualizacion'] = datetime.now()
        return super(Candidato, self).write(vals)
    
    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        args = args or []
        recs = self.browse()
        if not recs:
            recs = self.search([('dpi', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('nombre', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('apellido1', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('apellido2', operator, name)] + args, limit=limit)
        return recs.name_get()
    
    @api.model
    def name_get(self):
        result = []
        for candidato in self:
            name = f"{candidato.dpi or ''} - {candidato.nombre or ''} {candidato.apellido1 or ''} {candidato.apellido2 or ''}"
            result.append((candidato.id, name))
        return result
    
    def action_crear_incidencia(self):
        self.ensure_one()
        self.falta_razon = ''
        self.falta_detalle = ''
        self.falta_tiempo = False
        self.fecha_alta = False

        return {
            'type': 'ir.actions.act_window',
            'name': 'Crear incidencia',
            'res_model': 'contrataciones.incidencia',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'new',
            'context': {
                'default_model_id': self._name,
                'default_record_id': self.id,
            },
        }