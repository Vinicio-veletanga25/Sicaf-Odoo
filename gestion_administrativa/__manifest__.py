# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'Gestion Administrativa',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Gestion',
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base'],
    'data': ['security/ir.model.access.csv',
             'views/ges_cat_menu_view.xml',
             'views/ges_cat_cue_view.xml',
             'views/ges_cat_cen_view.xml',
             'views/ges_cat_fun_view.xml',
             'views/ges_cat_geo_view.xml'],
    'demo': [],
    'css': [],
    'update_xml': [],
    'application': True,
    'installable': True,
    'auto_install': False,
}