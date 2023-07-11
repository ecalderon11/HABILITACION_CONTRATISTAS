{
    'name': 'Habilitación de contrataciones',
    'summary': 'Módulo para gestionar contrataciones de candidatos y pruebas.',
    'version': '1.1.1',
    'category': 'Human Resources',
    'author': 'Energuate',
    'depends': ['base', 'hr'],
    'data': [
        'views/habilitacion_view.xml',
        'views/candidato_view.xml',
        'views/prueba_view.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}