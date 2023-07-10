from odoo import api, fields, models

class Candidato(models.Model):
    _name = "candidato.model"
    _description = "Candidato"

    dpi = fields.Integer(string='No. DPI')
    nombre = fields.Char()
    _sql_constraints = [
        ('dpi_uniq', 'unique (dpi)',
            'DPI ya registrado'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        return super(Candidato, self).create(vals_list)