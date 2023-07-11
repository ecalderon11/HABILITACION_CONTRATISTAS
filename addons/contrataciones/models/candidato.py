import re
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Candidato(models.Model):
    _name = 'contrataciones.candidato'
    _description = 'Candidato para contratación'

    dpi = fields.Integer(string='DPI', required=True)
    pasaporte = fields.Integer(string='Pasaporte')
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
    fecha_alta = fields.Date(string='Fecha de alta')
    departamento = fields.Char(string='Departamento')
    municipio = fields.Char(string='Municipio')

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
                
    @api.model
    def create(self, values):
        values['fecha_actualizacion'] = datetime.now()
        candidato = super(Candidato, self).create(values)
        return candidato

    def write(self, vals):
        vals['fecha_actualizacion'] = datetime.now()
        return super(Candidato, self).write(vals)
    
    @api.model
    def search_records(self, search_term):
        domain = ['|', '|', ('dpi', 'ilike', search_term), ('nombre', 'ilike', search_term), ('apellido1', 'ilike', search_term)]
        records = self.search(domain)
        return records