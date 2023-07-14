from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class Incidencia(models.Model):
    _name = 'incidencia'
    _description = 'Incidencias registradas al candidato'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    usuario             = fields.Many2one('res.users', string='Usuario', readonly=True, default=lambda self: self.env.user)
    fec_creacion        = fields.Datetime(string='Fecha de Creación', readonly=True, default=fields.Datetime.now)
    razon               = fields.Char(string='Razón', required=True)
    detalle             = fields.Text(string='Detalle', required=True)
    fec_penalizacion    = fields.Date(string='Fecha de alta')
    tiempo_penalizacion = fields.Selection([
                            ('definido', 'Definido'), 
                            ('indefinido', 'Indefinido')
                        ], string='Tiempo de Penalización', required=True)
    tiempo_fecha_penalizacion = fields.Char(string='Fecha de alta', compute='_compute_tiempo_fecha_penalizacion')

    #---------- On create/modify -----------
    @api.model
    def create(self, values):
        if values.get('tiempo_penalizacion') == 'definido' and not values.get('fec_penalizacion'):
            raise ValidationError('Dado que la penalización es definida, se debe especificar una fecha máxima para la misma.')
        elif values.get('fec_penalizacion'):
            fec_penalizacion = datetime.strptime(values.get('fec_penalizacion'), '%Y-%m-%d')
            if fec_penalizacion <= datetime.now():
                raise ValidationError('La fecha para finalizar la penalización debe de ser posterior a la fecha actual.')
        incidencia = super(Incidencia, self).create(values)
        candidato = incidencia.candidato_id
        if candidato:
            candidato.estado = 'lista_negra'
            candidato.fecha_modif = datetime.now()
        return incidencia
    
    #--------- Mostrar tiempo de incidencia --------
    @api.depends('tiempo_penalizacion', 'fec_penalizacion')
    def _compute_tiempo_fecha_penalizacion(self):
        for incidencia in self:
            tiempo_penalizacion = incidencia.tiempo_penalizacion
            if tiempo_penalizacion == 'definido':
                incidencia.tiempo_fecha_penalizacion = incidencia.fec_penalizacion
            else:
                tiempo_display_name = dict(incidencia.fields_get(allfields=['tiempo_penalizacion'])['tiempo_penalizacion']['selection']).get(incidencia.tiempo_penalizacion)
                incidencia.tiempo_fecha_penalizacion = tiempo_display_name