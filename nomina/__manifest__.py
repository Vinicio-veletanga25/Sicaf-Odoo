# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'nomina',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Contabilidad - Auditoria',
    'sequence': 15,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base','web_tree_no_open', 'gestion_administrativa','presupuesto','rrhh_nomina'],
    'data': ['security/ir.model.access.csv','views/com_menu.xml','views/com_view.xml'],
    'qweb': ['static/src/xml/qweb.xml'],
    'demo': [ ],
    'css': [ ],
    'update_xml': [ ],
    'installable': True,
    'auto_install': False,
    'application': True,
}