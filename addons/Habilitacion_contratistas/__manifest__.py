{
    'name': 'Habilitación de contratistas',
    'summary': 'Módulo para gestionar contrataciones de candidatos y pruebas.',
    'version': '1.0.0',
    'category': 'Human Resources',
    'author': 'Energuate',
    'depends': ['base', 'hr'],
    'data': [
        'views/views.xml',
        'views/menu.xml',
        'views/security.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}