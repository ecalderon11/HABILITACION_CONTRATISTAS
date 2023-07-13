from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Incidencia(models.Model):
    _name = 'incidencia'
    _description = 'Incidencia'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    razon               = fields.Char(string='Razón', required=True)
    detalle             = fields.Text(string='Detalle', required=True)
    fecha_penalizacion  = fields.Date(string='Fecha Penalización')
    tiempo_penalizacion = fields.Selection([
                            ('definido', 'Definido'), 
                            ('indefinido', 'Indefinido')
                        ], string='Tiempo de Penalización', required=True)

    #---------- On create/modify -----------
    @api.model
    def create(self, values):
        if values.get('tiempo_penalizacion') == 'definido' and not values.get('fecha_penalizacion'):
            raise ValidationError('Dado que la penalización es definida, se debe especificar una fecha máxima para la misma.')
        incidencia = super(Incidencia, self).create(values)
        candidato = incidencia.candidato_id
        if candidato:
            candidato.estado = 'lista_negra'
            candidato.fecha_modif = datetime.now()
        return incidencia