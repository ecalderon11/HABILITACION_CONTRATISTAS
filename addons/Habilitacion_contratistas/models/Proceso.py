from odoo import models, fields, api

class Proceso(models.Model):
    _name           = 'proceso'
    _description    = 'Procesos que no requieran prueba de probidad'
    subgerencia     = fields.Many2one('subgerencia', string='SubGerencia')
    codigo          = fields.Integer(string = 'Codigo')
    nombre          = fields.Char(string = 'Nombre')
    probidad        = fields.Boolean(string = 'probidad')

    @api.model
    def name_get(self, id=''):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo proceso (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        # Verifica si la llamada de este metodo es realizada desde un tree view (tupla)
        if id:
            # Obtiene el proceso basado en el id de la tupla y a partir de este
            # obtiene el nombre y codigo del proceso regresandolo.
            proceso = self.browse(int(id))
            name    = f"{proceso.codigo or ''} - {proceso.nombre or ''}"
            result.append((proceso.id, name))
        else:
            # Recorre cada registro y lo indexa en la salida en formato codigo - nombre
            for proceso in self:
                name = f"{proceso.codigo or ''} - {proceso.nombre or ''}"
                result.append((proceso.id, name))
        return result
    
    