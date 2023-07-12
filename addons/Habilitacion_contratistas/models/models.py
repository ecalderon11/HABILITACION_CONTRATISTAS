from odoo import models, fields

class Candidato(models.Model):
    _name = 'candidato'
    _description = 'Candidato'
    nombre      = fields.Char(string='Nombre', required=True)
    apellido_1  = fields.Char(string='Primer apellido')
    apellido_2  = fields.Char(string='Segundo apellido')
    estado      = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)


class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'
    nombre      = fields.Char(string='Nombre', required=True)
    estado      = fields.Selection([
                        ('activo', 'Activo'),
                        ('inactivo', 'Inactivo'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', required=True)

    # Definir los campos del modelo aquí
