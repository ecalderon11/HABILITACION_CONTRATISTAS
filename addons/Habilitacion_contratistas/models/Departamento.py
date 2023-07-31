from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Departamento(models.Model):
    _name           = 'departamento'
    _description    = 'Departamentos'
    municipio_id    = fields.One2many('municipio', 'departamento_id', string='Municipios')
    codigo          = fields.Char(string='Código')
    nombre          = fields.Char(string='Nombre')

    @api.model
    def name_get(self, id=''):
        result = []
        if id:
            departamento = self.browse(int(id))
            name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
            result.append((departamento.id, name))
        else:
            for departamento in self:
                name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
                result.append((departamento.id, name))
        return result
 
