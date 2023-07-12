from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'
    candidato_id    = fields.Many2one('candidato', 'Candidato')
    
    _sql_constraints = [
        ('candidato_id_uniq', 'unique (candidato_id)', 'El candidato ya esta ingresado.'),
    ]

    #---------- On create/modify -----------
    @api.model
    def create(self, values):
        candidato_id = values.get('candidato_id')
        if candidato_id:
            candidato = self.env['candidato'].browse(candidato_id)
            candidato.estado = 'providencia_solicitada'
            candidato.fecha_modif = datetime.now()
        return super(PruebaProvidencia, self).create(values)