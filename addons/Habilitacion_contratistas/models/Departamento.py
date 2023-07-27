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
 

class Municipio(models.Model):
    _name           = 'municipio'
    _description    = 'Ciudades o municipios'
    departamento_id = fields.Many2one('departamento', string='Departamento', required=True,
        help='Seleccione Provincia o Departamento al que pertenece la ciudad o municipio.'
    )
    codigo          =  fields.Char(string='Código postal',
        help='Código postal de la ciudad o municipio.'
    )
    nombre          = fields.Char(string='Nombre')

    @api.model
    def name_get(self, id=''):
        result = []
        if id:
            municipio = self.browse(int(id))
            name = f"{municipio.codigo or ''} - {municipio.nombre or ''}"
            result.append((municipio.id, name))
        else:
            for municipio in self:
                name = f"{municipio.codigo or ''} - {municipio.nombre or ''}"
                result.append((municipio.id, name))
        return result