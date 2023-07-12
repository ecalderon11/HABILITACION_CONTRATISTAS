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
    email_1     = fields.Char(string='Email 1')
    email_2     = fields.Char(string='Email 2')
    estado      = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)
    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)', 'El DPI a ingresar ya existe.'),
    ]
    
    @api.constrains('NumberIsLessThan')
    def _validate_dpi(self):
        for record in self:
            if record.dpi and NumberIsLessThan(record.dpi, 15):
                raise ValidationError("El DPI debe contener 15 caracteres o menos y solo dígitos numéricos.")
            if record.pasaporte and NumberIsLessThan(record.pasaporte, 15):
                raise ValidationError("El pasaporte debe contener 15 caracteres o menos y solo dígitos numéricos.")

    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        args = args or []
        recs = self.browse()
        if not recs:
            recs = self.search([('dpi', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('nombre', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('apellido_1', operator, name)] + args, limit=limit)
        if not recs:
            recs = self.search([('apellido_2', operator, name)] + args, limit=limit)
        return recs.name_get()
    
    @api.model
    def name_get(self):
        result = []
        for candidato in self:
            name = f"{candidato.dpi or ''} - {candidato.nombre or ''} {candidato.apellido_1 or ''} {candidato.apellido_2 or ''}"
            result.append((candidato.id, name))
        return result