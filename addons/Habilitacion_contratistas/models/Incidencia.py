from datetime import datetime, date
from odoo import models, fields, api
from odoo.exceptions import ValidationError
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Incidencia(models.Model):
    _name                       = 'candidato.incidencia'
    _description                = 'Incidencias cometidas por el candidato'
    autor                       = fields.Many2one('res.users', string='Autor', readonly=True)
    candidato                   = fields.Many2one('candidato', 'Candidato', readonly=True)
    razon                       = fields.Char(string='Razón', required=True)
    detalle                     = fields.Text(string='Detalle', required=True)
    fecha_alta                  = fields.Date(string='Fecha de alta')
    fecha_creacion              = fields.Datetime(string='Fecha de Creación', readonly=True)
    tiempo_penalizacion         = fields.Selection([
                                    ('definido', 'Definido'), 
                                    ('indefinido', 'Indefinido')
                                ], string='Tiempo de Penalización', required=True)
    tiempo_fecha_penalizacion   = fields.Char(string='Fecha de alta', compute='_compute_tiempo_fecha_penalizacion')
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('tiempo_penalizacion', 'fecha_alta')
    def _compute_tiempo_fecha_penalizacion(self):
        """
            Método llamado para mostrar en el listado de incidencias "indefinido" o la fecha si es que
            esta definida la fecha de alta
        """
        for incidencia in self:
            tiempo_penalizacion = incidencia.tiempo_penalizacion
            if tiempo_penalizacion == 'definido':
                incidencia.tiempo_fecha_penalizacion = incidencia.fecha_alta
            else:
                # Obtiene el texto que actualmente tiene la variable tiempo_penalización (texto, no valor)
                tiempo_display_name = dict(incidencia.fields_get(allfields=['tiempo_penalizacion'])['tiempo_penalizacion']['selection']).get(incidencia.tiempo_penalizacion)
                incidencia.tiempo_fecha_penalizacion = tiempo_display_name
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def create(self, values):
        """
            Método sobreescrito (@override) que es llamado siempre que se cree un nuevo registro en el
            modelo de Incidencia, aqui se verifica que se cumpla con los requisitos de la fecha de 
            penalización antes de añadir la incidencia y cambiar el estado de cliente de
            activo -> lista_negra
        """
        # Verifica si se ha definido una fecha limite de penalización, y si es asi que esta fecha
        # sea menor que la actual
        if values.get('tiempo_penalizacion') == 'definido' and not values.get('fecha_alta'):
            raise ValidationError('Dado que la penalización es definida, se debe especificar una fecha máxima para la misma.')
        elif values.get('fecha_alta'):
            fecha_alta = values.get('fecha_alta')
            if fecha_alta <= date.now():
                raise ValidationError('La fecha para finalizar la penalización debe de ser posterior a la fecha actual.')
        incidencia  = super(Incidencia, self).create(values)
        # Actualiza los datos de incidencia para mover al candidato a lista_negra
        candidato               = incidencia.candidato
        candidato.estado        = 'lista_negra'
        # Actualiza la solicitud para colocarla como "rechazada" si es que esta se encuentra activa
        # o en proceso
        solicitud = candidato.solicitud.filtered(lambda solicitud: solicitud.estado.codigo != "final" and solicitud.estado != "rechazo")
        if solicitud:
            # Termina el registro del tiempo del proceso actual
            solicitud_tiempo            = solicitud.tiempos.filtered(lambda tiempo: tiempo.estado == solicitud.estado)
            solicitud_tiempo.fecha_fin  = datetime.now()
            solicitud_tiempo.autor      = self.env.user
            # Actualiza la solicitud actual para terminarla y marcarla como "Rechazada"
            solicitud.estado            = self.env['solicitud.estado'].search([('codigo', '=', 'rechazo')]).id 
            solicitud.fecha_fin_solic   = datetime.now()
        return incidencia
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------