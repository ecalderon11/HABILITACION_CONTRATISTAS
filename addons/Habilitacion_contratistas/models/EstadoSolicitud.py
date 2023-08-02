from odoo import models, fields, api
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
    @api.model
    def name_get(self):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo Estado (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        for estado in self:
            name    = f"{estado.estado_detalle or ''}"
            result.append((estado.id, name))
        return result
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------