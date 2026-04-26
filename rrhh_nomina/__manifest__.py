# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'TALENTO HUMANO - TTHH',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Nomina',
    'sequence': 5,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base', 'gestion_administrativa', 'presupuesto', 'compras'],
    'data': ['security/ir.model.access.csv', 'views/tthh/ges_rrhh_view.xml', 'views/tthh/ges_rrhh_empleado_view.xml',
             'views/tthh/ges_rrhh_planificacion_view.xml', 'views/tthh/ges_rrhh_partida_view.xml', 'views/tthh/ges_rrhh_personal_view.xml',
             'views/tthh/ges_rrhh_banco_view.xml', 'views/tthh/ges_rrhh_capacitacion_view.xml', 'views/tthh/ges_rrhh_distributivo.xml',
             'views/tthh/ges_rrhh_contacto_view.xml',  'views/tthh/ges_rrhh_motivo_view.xml', 'views/tthh/ges_rrhh_sueldo_basico.xml',
             'views/tthh/ges_rrhh_nacionalidad_indigena_view.xml', 'views/tthh/ges_rrhh_tipo_capacitacion_view.xml',
             'views/tthh/ges_rrhh_trayectoria_laboral_view.xml', 'views/tthh/ges_rrhh_njs_view.xml', 'views/tthh/ges_rrhh_sp_view.xml',
             'views/tthh/ges_rrhh_spa_view.xml', 'views/tthh/ges_rrhh_sps_view.xml', 'views/tthh/ges_rrhh_accion_personal_view.xml',
             'views/tthh/ges_rrhh_evaluacion_desempeno_view.xml', 'views/tthh/ges_rrhh_nacionalidad_view.xml', 'views/tthh/ges_rrhh_cargo_view.xml',
             'views/tthh/ges_rrhh_informacion_academica_view.xml', 'views/tthh/ges_rrhh_declaracion_bienes_view.xml',
             'views/tthh/ges_rrhh_logro_view.xml', 'views/tthh/ges_rrhh_publicacion_view.xml', 'views/tthh/ges_rrhh_patente_view.xml', 'views/tthh/ges_rrhh_wizard_view.xml'],
    "qweb": ['static/src/xml/qweb.xml'],
    'demo': [],
    'css': [],
    'update_xml': [],
    'installable': True,
    'auto_install': False,
    'application': True,
}
