from odoo import models, fields
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class TiemposSolicitud(models.Model):
    """
        Modelo utilizado para registrar los tiempos de inicio y fin
        de cada "bloque" o estado en los que estuvo la solicitud.
    """
    _name           = 'solicitud.tiempos'
    _description    = 'Tiempos de solicitud de entrada y salida'
    autor           = fields.Many2one('res.users', readonly=True)
    estado          = fields.Many2one('solicitud.estado', readonly=True)
    solicitud       = fields.Many2one('solicitud', readonly=True)
    fecha_fin       = fields.Datetime(string='Fecha de finalización', readonly=True)
    fecha_inicio    = fields.Datetime(string='Fecha de inicio', readonly=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------