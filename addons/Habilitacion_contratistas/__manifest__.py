{
    'name': 'Habilitación de contratistas',
    'summary': 'Módulo para gestionar contrataciones de candidatos y pruebas.',
    'version': '1.0.0',
    'category': 'Human Resources',
    'author': 'Energuate',
    'depends': ['base', 'hr'],
    'data': [
        'views/security.xml',
        'views/menu.xml',

        'views/contratista/view_ver_solicitudes_realizadas.xml',
        'views/contratista/view_buscar_candidatos.xml',
        'views/contratista/filtro.xml',
        'views/contratista/menu.xml',

        'views/gestor/view_ver_autorizables.xml',
        'views/gestor/menu.xml',

        'views/providencia/view_ver_autorizables.xml',
        'views/providencia/menu.xml',

        'views/candidato/view_form.xml',
        'views/candidato/view_ver_todos.xml',
        'views/candidato/filtro.xml',
        'views/candidato/menu.xml',

        'views/documento/view_documento_ver_documentos_subidos.xml',
        'views/documento/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}