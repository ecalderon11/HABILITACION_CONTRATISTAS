from odoo import models, fields, api
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Municipio(models.Model):
    """
        Modelo para almacenar los municipios existentes en cada 
        departamento de Guatemala.
    """
    _name           = 'departamento.municipio'
    _description    = 'Ciudades o municipios'
    departamento    = fields.Many2one('departamento', required=True)
    codigo          = fields.Char(string='Código postal', help='Código postal de la ciudad o municipio.')
    nombre          = fields.Char(string='Nombre')
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def name_get(self, id=''):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo Municipio (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        # Verifica si la llamada de este metodo es realizada desde un tree view (tupla)
        if id:
            # Obtiene el municipio basado en el id de la tupla y a partir de este
            # obtiene el nombre y codigo del municipio regresandolo.
            municipio   = self.browse(int(id))
            name        = f"{municipio.codigo or ''} - {municipio.nombre or ''}"
            result.append((municipio.id, name))
        else:
            # Recorre cada registro y lo indexa en la salida en formato codigo - nombre
            for municipio in self:
                name    = f"{municipio.codigo or ''} - {municipio.nombre or ''}"
                result.append((municipio.id, name))
        return result
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------