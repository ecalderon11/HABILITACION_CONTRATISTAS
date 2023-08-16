from odoo import models, fields
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Candidato(models.Model):
    """
        Modelo para representar los datos historicos del candidato al cual se 
        le ha realizado la solicitud
    """
    _name           = 'candidato.historico'
    _description    = 'Registro historico de candidato en solicitud'
    autor           = fields.Many2one('res.users', string='Autor', readonly=True, default=lambda self: self.env.user)
    departamento    = fields.Many2one('departamento', 'Departamento')
    departamento_ex = fields.Many2one('departamento', string='Departamento de origen')
    empresa         = fields.Many2one('res.company', string='Empresa')
    estado_solicit  = fields.Many2one('solicitud.estado', string='Estado de la solicitud')
    municipio       = fields.Many2one('departamento.municipio', 'Municipio')
    municipio_ex    = fields.Many2one('departamento.municipio', string='Municipio o provincia de origen')
    solicitud       = fields.Many2one('solicitud', 'Solicitud')
    apellido_1      = fields.Char(string='Primer apellido')
    apellido_2      = fields.Char(string='Segundo apellido')
    direccion       = fields.Char(string='Dirección')
    dpi             = fields.Char(string='DPI')
    dpi_formatted   = fields.Char(string='DPI')
    dpi_search      = fields.Char(string='DPI')
    email_1         = fields.Char(string='Email 1')
    email_2         = fields.Char(string='Email 2')
    emerg_nombre    = fields.Char(string='Contacto de emergencia')
    emerg_telefono  = fields.Char(string='Teléfono de emergencia')
    nombre          = fields.Char(string='Nombre')
    ocupacion       = fields.Char(string='Ocupación')
    pasaporte       = fields.Char(string='Pasaporte')
    telefono        = fields.Char(string='Télefono')
    usuario         = fields.Char(string='Usuario')
    fecha_egreso    = fields.Date(string='Fecha egreso')
    fecha_ingreso   = fields.Date(string='Fecha ingreso')
    fecha_hold      = fields.Date(string='Fecha de finalización de espera por proceso rechazado')
    fecha_nac       = fields.Date(string='Fecha de nacimiento')
    fecha_modif     = fields.Datetime(string='Fecha de copia de datos')
    foto            = fields.Image(string='Fotografia')
    cantidad_hijos  = fields.Integer(string='Cantidad de hijos')
    estado          = fields.Selection([
                        ('hold', 'Hold'),
                        ('activo', 'Activo'),
                        ('en_proceso', 'En proceso'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado')
    estado_civil    = fields.Selection([
                        ('soltero', 'Soltero'),
                        ('casado', 'Casado'),
                        ('unido', 'Unido'),
                        ('non', 'No indicado')
                    ], string='Estado civil')
    genero          = fields.Selection([
                        ('femenino', 'Femenino'),
                        ('masculino', 'Masculino'),
                        ('non', 'No indicado')
                    ], string='Género')
    nivel_estudio   = fields.Selection([
                        ('ninguno', 'Ninguno'),
                        ('primaria', 'Primaria'),
                        ('secundaria', 'Secundaria'),
                        ('bachdiv', 'Bachillerato/Diversificado'),
                        ('diplomado', 'Diplomado'),
                        ('universitario', 'Universitario'),
                        ('maestria', 'Maestria'),
                        ('doctorado', 'Doctorado'),
                        ('non', 'No indicado')
                    ], string='Nivel de estudios')
    tipo_sangre     = fields.Selection([
                        ('ap', 'A+'),
                        ('an', 'A-'),
                        ('bp', 'B+'),
                        ('bn', 'B-'),
                        ('abp', 'AB+'),
                        ('abn', 'AB-'),
                        ('op', 'O+'),
                        ('on', 'O-'),
                        ('non', 'No indicado')
                    ], string='Tipo de sangre')
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------