# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'Presupuesto',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Presupuesto',
    'sequence': 5,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base', 'gestion_administrativa', 'contabilidad'],
    'data': [
            # Agregar todos los archivos tipo DATA
            #'data/pre_cat_data.xml',
            # Agregar todos los archivos tipo ACCES
            'security/ir.model.access.csv',
            # Agregar todos los archivos tipo VIEWS
             'views/pre_template.xml',
             'views/pre_cat_view.xml',
             'views/pre_pro_view.xml',
             'views/pre_for_view.xml',
             'views/pre_apr_view.xml',
             'views/pre_cer_view.xml',
             'views/pre_com_view.xml',
             'views/pre_ref_view.xml',
             'views/pre_menu.xml'],
    'demo': [],
    'qweb': [],
    'update_xml': [],
    'application': True,
    'installable': True,
    'auto_install': False
}
