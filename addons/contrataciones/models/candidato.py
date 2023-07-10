import re
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Candidato(models.Model):
    _name = 'contrataciones.candidato'
    _description = 'Candidato para contratación'

    dpi = fields.Integer(string='DPI', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    apellido = fields.Char(string='Apellido', required=True)
    telefono = fields.Integer(string='Telefono')
    correo = fields.Char(string='Correo electrónico')
    direccion = fields.Char(string='Direccion')
    fecha_nacimiento = fields.Date(string='Fecha de Nacimiento')

    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)',
            'El DPI a ingresar ya existe.')
    ]

    @api.constrains('correo')
    def _check_correo_format(self):
        for candidato in self:
            if candidato.correo:
                if not re.match(r"[^@]+@[^@]+\.[^@]+", candidato.correo):
                    raise ValidationError("El correo electrónico no tiene un formato válido.")
                
    @api.model
    def create(self, values):
        candidato = super(Candidato, self).create(values)
        return candidato
    
    @api.model
    def search_candidates(self, search_text):
        candidates = self.search([
            '|', ('dpi', 'ilike', search_text),
            '|', ('nombre', 'ilike', search_text),
            '|', ('apellido', 'ilike', search_text),
            '|', ('telefono', 'ilike', search_text),
            '|', ('correo', 'ilike', search_text),
            '|', ('direccion', 'ilike', search_text),
            '|', ('fecha_nacimiento', 'ilike', search_text),
            ('fecha_nacimiento', '=', search_text),
        ])
        return candidates