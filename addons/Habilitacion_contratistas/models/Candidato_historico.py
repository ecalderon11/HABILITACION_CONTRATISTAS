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
    departamento    = fields.Many2one('departamento', 'Departamento', required=True)
    departamento_ex = fields.Many2one('departamento', string='Departamento de origen', required=True)
    empresa         = fields.Many2one('res.company', string='Empresa')
    municipio       = fields.Many2one('departamento.municipio', 'Municipio', required=True)
    municipio_ex    = fields.Many2one('departamento.municipio', string='Municipio o provincia de origen', required=True)
    solicitud       = fields.Many2one('solicitud', string='Solicitud')
    incidencias     = fields.One2many('candidato.incidencia', 'candidato', string='Incidencias')
    apellido_1      = fields.Char(string='Primer apellido')
    apellido_2      = fields.Char(string='Segundo apellido')
    direccion       = fields.Char(string='Dirección')
    dpi             = fields.Char(string='DPI', required=True)
    dpi_formatted   = fields.Char(string='DPI', compute='_compute_dpi_format', store=True)
    dpi_search      = fields.Char(string='DPI')
    email_1         = fields.Char(string='Email 1')
    email_2         = fields.Char(string='Email 2')
    emerg_nombre    = fields.Char(string='Contacto de emergencia')
    emerg_telefono  = fields.Char(string='Teléfono de emergencia')
    nombre          = fields.Char(string='Nombre', required=True)
    ocupacion       = fields.Char(string='Ocupación')
    pasaporte       = fields.Char(string='Pasaporte')
    telefono        = fields.Char(string='Télefono')
    usuario         = fields.Char(string='Usuario')
    fecha_egreso    = fields.Date(string='Fecha egreso')
    fecha_ingreso   = fields.Date(string='Fecha ingreso')
    fecha_hold      = fields.Date(string='Fecha de finalización de espera por prueba de probidad fallida', readonly=True)
    fecha_modif     = fields.Date(string='Fecha de actualización de datos', readonly=True)
    fecha_nac       = fields.Date(string='Fecha de nacimiento', required=True)
    foto            = fields.Image(string='Fotografia', max_width=500, max_height=500)
    cantidad_hijos  = fields.Integer(string='Cantidad de hijos')
    estado          = fields.Selection([
                        ('hold', 'Hold'),
                        ('activo', 'Activo'),
                        ('en_proceso', 'En proceso'),
                        ('lista_negra', 'En lista negra')
                    ], string='Estado', default='activo', readonly=True, required=True)
    estado_civil    = fields.Selection([
                        ('soltero', 'Soltero'),
                        ('casado', 'Casado'),
                        ('unido', 'Unido'),
                        ('non', 'No indicado')
                    ], string='Estado civil', default='non', required=True)
    genero          = fields.Selection([
                        ('femenino', 'Femenino'),
                        ('masculino', 'Masculino'),
                        ('non', 'No indicado')
                    ], string='Género', default='non', required=True)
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
                    ], string='Nivel de estudios', default='non', required=True)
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
                    ], string='Tipo de sangre', default='non', required=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------