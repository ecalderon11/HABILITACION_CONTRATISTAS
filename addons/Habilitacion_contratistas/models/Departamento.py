from odoo import models, fields, api
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Departamento(models.Model):
    """
        Modelo para almacenar los Departamentos existentes en Guatemala
    """
    _name           = 'departamento'
    _description    = 'Departamentos'
    municipios      = fields.One2many('departamento.municipio', 'departamento', string='Municipios')
    codigo          = fields.Char(string='Código')
    nombre          = fields.Char(string='Nombre')
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def name_get(self, id=''):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo Departamento (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        # Verifica si la llamada de este metodo es realizada desde un tree view (tupla)
        if id:
            # Obtiene el departamento basado en el id de la tupla y a partir de este
            # obtiene el nombre y codigo del departamento regresandolo.
            departamento = self.browse(int(id))
            name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
            result.append((departamento.id, name))
        else:
            # Recorre cada registro y lo indexa en la salida en formato codigo - nombre
            for departamento in self:
                name = f"{departamento.codigo or ''} - {departamento.nombre or ''}"
                result.append((departamento.id, name))
        return result
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
 
