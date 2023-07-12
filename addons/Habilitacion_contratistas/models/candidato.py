from odoo import models, fields, api
from odoo.exceptions import ValidationError
from .verificacion import NumberIsLessThan

class Candidato(models.Model):
    _name = 'candidato'
    _description = 'Candidato'
    dpi         = fields.Char(string='DPI', required=True, size=15)
    nombre      = fields.Char(string='Nombre', required=True)
    apellido_1  = fields.Char(string='Primer apellido')
    apellido_2  = fields.Char(string='Segundo apellido')
    estado      = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)
    
    @api.constrains('NumberIsLessThan')
    def _validate_dpi(self):
        for record in self:
            if record.dpi and NumberIsLessThan(record.dpi, 15):
                raise ValidationError("El DPI debe contener 15 caracteres o menos y solo dígitos numéricos.")
            if record.pasaporte and NumberIsLessThan(record.pasaporte, 15):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")

