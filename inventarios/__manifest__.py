# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': 'inventario',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Contabilidad - Auditoria',
    'sequence': 15,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': """ SICAF - Sistema Informatico Contabilidad Auditoria Financiero """,
    'depends': ['base','web_tree_no_open','compras','gestion_administrativa','presupuesto'],
    'data': ['security/ir.model.access.csv','views/inv_men_view.xml','views/inv_bod_view.xml','views/inv_ing_view.xml','views/inv_ordenBodega_view.xml','views/inv_kardex_view.xml','views/inv_Egreso_view.xml'
    ,'views/inv_cua_fisico.xml'],
    "qweb": ["views/qweb.xml"],
    'demo': [ ],
    'css': [ ],
    #EJECUTAR AL INICIO METODOS KARDEX UNA SOLA VEZ 
    #'update_xml': ['static/sql/metodos_kardex.sql'],
    'installable': True,
    'auto_install': False,
    'application': True,
}