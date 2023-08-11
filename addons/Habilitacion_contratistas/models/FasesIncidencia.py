from odoo import models, fields, api
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class FasesIncidencia(models.Model):
    """
        Modelo utilizado para registrar las fases de inicio a fin
        de cada fase de la incidencia antes de su aprobacion.
    """
    _name           = 'candidato.incidencia.fases'
    _description    = 'Fases de aprobación de incidencia'
    autor           = fields.Many2one('res.users', readonly=True)
    estado          = fields.Many2one('candidato.incidencia.estado', readonly=True)
    incidencia      = fields.Many2one('candidato.incidencia', readonly=True)
    fecha_fin       = fields.Datetime(string='Fecha de finalización', readonly=True)
    fecha_inicio    = fields.Datetime(string='Fecha de inicio', readonly=True)
    tiempo_total    = fields.Float(string='Tiempo total (horas)', compute='_compute_tiempo_total', readonly=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_tiempo_total(self):
        for registro in self:
            if registro.fecha_inicio and registro.fecha_fin:
                tiempo_diferencia = registro.fecha_fin - registro.fecha_inicio
                registro.tiempo_total = tiempo_diferencia.total_seconds() / 3600.0
            else:
                registro.tiempo_total = 0.0
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------