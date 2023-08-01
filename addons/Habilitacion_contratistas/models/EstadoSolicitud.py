from odoo import models, fields
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class EstadoSolicitud(models.Model):
    """
        Modelo utilizado para registrar los estados posibles para
        cada solicitud.
    """
    _name           = 'solicitud.estado'
    _description    = 'Estado de solicitud'
    codigo          = fields.Char(string='Codigo de estado', readonly=True)
    estado          = fields.Char(string='Estado de la solicitud', readonly=True)
    estado_detalle  = fields.Char(string='Estado de la solicitud', readonly=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------