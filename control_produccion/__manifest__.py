# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'control_produccion',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Contabilidad - Auditoria',
    'sequence': 15,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base'],
    'data': ['security/ir.model.access.csv','views/cos_pro_view.xml'],
    'demo': [ ],
    'css': [ ],
    'update_xml': [ ],
    'installable': True,
    'auto_install': False,
    'application': True,
}
