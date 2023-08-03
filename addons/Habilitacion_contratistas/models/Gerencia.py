from odoo import models, fields, api


class Gerencia (models.Model):
    _name = 'gerencia'
    _description = 'Gerencias de la empresa'
    subgerencias = fields.One2many('subgerencia', 'gerencia', string='SubGerencias')
    codigo = fields.Integer(string = 'Codigo')
    nombre = fields.Char(string = 'Nombre')
    


class SubGerencia(models.Model):
    _name = 'subgerencia'
    _description = 'Desglose de las gerencias de la empresa'
    gerencia = fields.Many2one('gerencia', string='gerencia')
    codigo = fields.Integer(string = 'codigo')
    nombre = fields.Char(string = 'nombre')


    @api.model
    def name_get(self, id=''):
        """
            Método sobreescrito (@override) que es llamado cuando se obtienen 
            todos los registros del modelo subgerencia (se obtiene las tuplas de modelo
            e id del modelo) y en lugar de esto regresa un campo de texto personalizado.
        """
        result = []
        # Verifica si la llamada de este metodo es realizada desde un tree view (tupla)
        if id:
            # Obtiene el subgerencia basado en el id de la tupla y a partir de este
            # obtiene el nombre y codigo del subgerencia regresandolo.
            subgerencia = self.browse(int(id))
            name = f"{subgerencia.codigo or ''} - {subgerencia.nombre or ''}"
            result.append((subgerencia.id, name))
        else:
            # Recorre cada registro y lo indexa en la salida en formato codigo - nombre
            for subgerencia in self:
                name = f"{subgerencia.codigo or ''} - {subgerencia.nombre or ''}"
                result.append((subgerencia.id, name))
        return result
    