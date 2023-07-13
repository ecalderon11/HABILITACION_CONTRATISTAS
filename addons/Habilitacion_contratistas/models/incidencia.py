from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Incidencia(models.Model):
    _name = 'incidencia'
    _description = 'Incidencia'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    usuario_id          = fields.Many2one('res.users', string='Usuario', readonly=True, default=lambda self: self.env.user)
    fec_creacion        = fields.Datetime(string='Fecha de Creación', readonly=True, default=fields.Datetime.now)
    razon               = fields.Char(string='Razón', required=True)
    detalle             = fields.Text(string='Detalle', required=True)
    fecha_penalizacion  = fields.Date(string='Fecha Penalización')
    tiempo_penalizacion = fields.Selection([
                            ('definido', 'Definido'), 
                            ('indefinido', 'Indefinido')
                        ], string='Tiempo de Penalización', required=True)
    tiempo_fecha_penalizacion = fields.Char(string='Tiempo y Fecha Penalización', compute='_compute_tiempo_fecha_penalizacion')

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
    
    #--------- Mostrar tiempo de incidencia --------
    @api.depends('tiempo_penalizacion', 'fecha_penalizacion')
    def _compute_tiempo_fecha_penalizacion(self):
        for incidencia in self:
            tiempo_penalizacion = incidencia.tiempo_penalizacion
            fecha_penalizacion = incidencia.fecha_penalizacion
            if tiempo_penalizacion == 'definido':
                incidencia.tiempo_fecha_penalizacion = fecha_penalizacion
            else:
                tiempo_display_name = dict(incidencia.fields_get(allfields=['tiempo_penalizacion'])['tiempo_penalizacion']['selection']).get(incidencia.tiempo_penalizacion)
                incidencia.tiempo_fecha_penalizacion = tiempo_display_name