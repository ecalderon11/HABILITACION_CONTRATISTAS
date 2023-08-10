{
    'name': 'Habilitación de contratistas',
    'summary': 'Módulo para gestionar contrataciones de candidatos y pruebas.',
    'description': 'Módulo de gestión de contrataciones de candidatos y el seguimiento de estos durante su proceso.',
    'version': '1.5.1',
    'category': 'Human Resources',
    'author': 'Energuate',
    'data': [
        'data/solicitud.estado.csv',
        'data/departamento.csv',
        'data/departamento.municipio.csv',
        'data/res.company.csv',
        'data/gerencia.csv',
        'data/candidato.incidencia.estado.csv',
        'data/subgerencia.csv',
        'data/proceso.csv',
        
        'security/Groups.xml',
        'security/Candidato.xml',
        'security/Documento.xml',
        'security/Gerencia.xml',
        'security/Incidencia.xml',
        'security/Proceso.xml',
        'security/Solicitud.xml',
        
        'views/menu_principal.xml',
        'views/filtro.xml',

        'views/solicitud/view_form.xml',
        
        'views/candidato/view_ver_solicitudes.xml',
        'views/candidato/view_ver_todos.xml',
        'views/candidato/view_form.xml',
        'views/candidato/menu.xml',
        
        'views/documento/view_subir_documento.xml',

        'views/contratista/view_ver_solicitudes_realizadas.xml',
        'views/contratista/view_buscar_candidatos.xml',
        'views/contratista/view_subir_dpi_cv.xml',
        'views/contratista/menu.xml',

        'views/gestor/view_ver_autorizables.xml',
        'views/gestor/menu.xml',

        'views/incidencia/view_incidencia_documento.xml',
        'views/incidencia/view_incidencia_ver_aprobar.xml',
        'views/incidencia/view_incidencia_ver_todas.xml',
        'views/incidencia/menu.xml',

        'views/probidad/view_ver_autorizables.xml',
        'views/probidad/menu.xml',

        'views/gerencia/view_form.xml',
        'views/gerencia/view_tree.xml',
        'views/gerencia/menu.xml',
        
        'views/user/create_user.xml',

    ],
    'external_dependencies': {
        'python': ['pdf-compressor', 'python-dotenv'],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}