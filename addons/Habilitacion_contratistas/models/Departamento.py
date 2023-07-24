from odoo import models, fields, api

class Departamento(models.Model):
    _name           = 'departamento'
    _description    = 'Ciudades o municipios'
    municipio_id    = fields.One2many('municipio', 'departamento_id', string='Municipios')
    codigo          = fields.Char(string='Codigo')
    nombre          = fields.Char(string='Nombre')
    @api.model
    def name_search(self, name, args=[], operator='ilike', limit=100):
        recs = self.browse()
        if not recs:
            recs = self.search([('nombre', operator, name)] + args, limit=limit)
        return recs.getFullName(name)
    def getFullName(self, name):
        result = []
        for departamento in self:
            name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
            result.append((departamento.id, name))
        return result
    @api.model
    def name_get(self):
        result = []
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
        help='Codigo postal de la ciudad o municipio.'
    )
    nombre          = fields.Char(string='Nombre')

    @api.model
    def name_search(self, name, args=[], operator='ilike', limit=100):
        recs = self.browse()
        if not recs:
            recs = self.search([('nombre', operator, name)] + args, limit=limit)
        return recs.getFullName(name)
    def getFullName(self, name):
        result = []
        for departamento in self:
            name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
            result.append((departamento.id, name))
        return result
    @api.model
    def name_get(self):
        result = []
        for departamento in self:
            name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
            result.append((departamento.id, name))
        return result