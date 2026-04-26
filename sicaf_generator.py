# -*- coding: utf-8 -*-
##############################################################################
#
#   SICAF - Copyright  2019
#
##############################################################################

import sys, dia, os
import zipfile

class Klass :
    def __init__ (self, name) :
        self.name = name
        self.attributes = []
        self.stereotype = ""
        self.operations = []
        self.comment = ""
        self.parents = []
        self.templates = []
        self.inheritance_type = ""
    def AddAttribute(self, name, type, visibility, value, comment) :
        self.attributes.append((name, (type, visibility, value, comment)))
    def AddOperation(self, name, type, visibility, params, inheritance_type, comment, class_scope) :
        self.operations.append((name,(type, visibility, params, inheritance_type, comment, class_scope)))
    def SetComment(self, s) :
        self.comment = s
    def AddParent(self, parent):
        self.parents.append(parent)
    def AddTemplate(self, template):
        self.templates.append(template)
    def SetInheritance_type(self, inheritance_type):
        self.inheritance_type = inheritance_type

class ObjRenderer :
    "Implementa la interfaz de renderizado de objetos y transforma el diagrama en su representación interna"
    def __init__ (self) :
        # Un diccionario vacío de clases
        self.klasses = {}
        self.klass_names = []
        self.packages = {}
        self.arrows = []
        self.klass_stereotype = []
        self.filename = ""
        
    def begin_render (self, data, filename) :
        self.filename = filename
        for layer in data.layers :
            for o in layer.objects :
                if o.type.name == "UML - Class" :
                    k = Klass (o.properties["name"].value)
                    k.SetComment(o.properties["comment"].value)
                    k.stereotype = o.properties["stereotype"].value
                    if o.properties["abstract"].value:
                        k.SetInheritance_type("abstract")
                    if o.properties["template"].value:
                        k.SetInheritance_type("template")
                    for op in o.properties["operations"].value :
                        params = []
                        for par in op[8] :
                            params.append((par[0], par[1]))
                        k.AddOperation (op[0], op[1], op[4], params, op[5], op[2], op[7])
                    for attr in o.properties["attributes"].value :
                        k.AddAttribute(attr[0], attr[1], attr[4], attr[2], attr[3])
                    self.klasses[o.properties["stereotype"].value+'.'+o.properties["name"].value] = k
                    self.klass_names += [o.properties["name"].value]
                    self.packages.setdefault(o.properties["stereotype"].value, []).append(o.properties["name"].value)
                    self.klass_stereotype += [o.properties["stereotype"].value+'.'+o.properties["name"].value]
                    
        edges = {}
        for layer in data.layers :
            for o in layer.objects :
                for c in o.connections:
                    for n in c.connected:
                        if not n.type.name in ("UML - Generalization", "UML - Realizes"):
                            continue
                        if str(n) in edges:
                            continue
                        edges[str(n)] = None
                        if not (n.handles[0].connected_to and n.handles[1].connected_to):
                            continue
                        par = n.handles[0].connected_to.object
                        chi = n.handles[1].connected_to.object
                        if not par.type.name == "UML - Class" and chi.type.name == "UML - Class":
                            continue
                        par_name = par.properties["name"].value
                        chi_name = chi.properties["name"].value
                        if n.type.name == "UML - Generalization":
                            self.klasses[o.properties["stereotype"].value+'.'+chi_name].AddParent(par_name)
                        else: self.klasses[o.properties["stereotype"].value+'.'+chi_name].AddTemplate(par_name)
                    
    def end_render(self) :
        # Sin esto nos acumularíamos información de cada pase
        self.attributes = []
        self.operations = {}

class ODOORenderer(ObjRenderer) : 
    def __init__(self) :
        ObjRenderer.__init__(self)

    def data_get(self):
        return {
            'file': self.filename,
            'module': os.path.basename(self.filename).split('.')[-2].lower(),
            'folder': os.path.basename(self.filename).split('.')[-2]
        }

    def terp_get(self):
        vistas=""
        for key in self.packages.keys():
            vistas += ',\'views/'+key.replace('.','_')+'_view.xml\''
        
        terp = """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
{
    'name': '%s',
    'version': '0.1',
    'author': 'SICAF',
    'website': 'http://www.sicaf.com.ec',
    'category': 'Contabilidad - Auditoria',
    'sequence': 15,
    'summary': 'Sistema Informatico Contabilidad Auditoria Financiero',
    'description': \"\"\" SICAF - Sistema Informatico Contabilidad Auditoria Financiero \"\"\",
    'depends': ['base'],
    'data': ['security/ir.model.access.csv'%s],
    'demo': [ ],
    'css': [ ],
    'update_xml': [ ],
    'installable': True,
    'auto_install': False,
    'application': True,
}""" % (self.data_get()['folder'], vistas)
        return terp

    def html_get(self):
        return """
    <section class="oe_container">
        <div class="oe_row oe_spaced">
            <div class="oe_span12">
                <h2 class="oe_slogan">%s</h2>
                <h3 class="oe_slogan">SUBMODULO - SICAF (Sistema Informatico Contabilidad Auditoria Financiero)</h3>
            </div>
            <div class="oe_span12">
                <p>Sistema Informatico Contabilidad Auditoria Financiero - SUBMODULO</p>
            </div>
        </div>
    </section>
    <section class="oe_container oe_dark"></section>
    """  % (self.data_get()['folder'], )

    def less_get(self):
        return """
    /*------------------------------
    * Coloque aqui los estilos
    *-------------------------------
    */"""

    def java_get(self):
        return """
    /*------------------------------
    * Coloque aqui las funciones
    *-------------------------------
    */"""
    
    def report_get(self):
        result = """<?xml version="1.0" encoding="utf-8"?>
<odoo>
</odoo>"""
        return result

    def init_get(self):
        return """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
\n\nfrom . import models"""

    def init_test_get(self):
        return """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
\n\nfrom . import Test%(module)s""" % {'module': self.data_get()['folder']}

    def test_get(self):
        result = """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
\n\nfrom odoo.tests import TransactionCase, tagged \n\n
"""
        result += "class Test%s(common.TransactionCase):\n" % (self.data_get()['folder'],)
        result += """   def test_some_action(self): \n      pass\n """
        return result
    
    def security_get(self):
        header = """"id","name","model_id:id","group_id:id","perm_read","perm_write","perm_create","perm_unlink"\n"""
        
        rows = """"access_%s","%s","model_%s","base.group_user",1,1,1,1"""
        for clas in self.klass_stereotype:
            cname = clas.replace('.', '_').lower()
            header += rows % (cname, clas, cname) + '\n'
        return header

    def get_label(self, attrs):
        label = None
        if attrs[0] == 'Many2many':
            for att in attrs[2].split(','):
                if 'string' in att:
                    label = att[8:]
            if not label:
                label = attrs[2].split(',')[4]
        if attrs[0] == 'One2many':
            for att in attrs[2].split(','):
                if 'string' in att:
                    label = att[8:]
            if not label:
                label = attrs[2].split(',')[2]
        if attrs[0] == 'Text':
            for att in attrs[2].split(','):
                if 'string' in att:
                    label = att[8:]
            if not label:
                label = attrs[2].split(',')[0]
        return label

    def view_class_get(self, key, cn, cd):
        data = self.data_get()
        i = 1
        fields_form = fields_tree = ""
        cols = {}
        for sa,attr in cd.attributes:
            cols[sa] = True
            attrs = ''
            if attr[0] in ('One2many', 'Many2many', 'Text'):
                attrs='colspan="4" nolabel="1" '
                field_label = self.get_label(attr)
                fields_form += ("                <separator string=%s colspan=\"4\"/>\n") % (field_label or 'Unknown')
            fields_form += ("                <field name=\"%s\" "+attrs+"select=\"%d\"/>\n") % (sa,i)
            if attr[0] not in ('One2many', 'Many2many'):
                fields_tree += "                <field name=\"%s\"/>\n" % (sa,)
            if (i==2) or not i:
                i=-1
            i += 1
        data['form']= fields_form[:-1]
        data['tree']= fields_tree[:-1]
        data['name_id']= (key+'.'+cn).replace('.','_').lower()
        data['model']= (key+'.'+cn).lower()
        data['menu']= cn.replace('.','_').upper()
        data['name']= cn.replace('_','.').lower()
        data['name_en']= data['menu'].split('/')[-1]
        data['key']= key.replace('.','_').lower()
        data['mode'] = 'tree,pivot,form'
        if 'date' in cols:
            data['mode']='tree,pivot,form,calendar'
        result = """
    <!-- VISTA FORM: %(menu)s -->
    <record model="ir.ui.view" id="view_%(name_id)s_form">
        <field name="name">%(name)s.form</field>
        <field name="model">%(model)s</field>
        <field name="type">form</field>
        <field name="arch" type="xml">
            <form string="%(name)s">
            <group col="4" colspan="2">
%(form)s
            </group>
            </form>
        </field>
    </record>
    <!-- FIN VISTA FORM: %(menu)s -->

    <!-- VISTA TREE: %(menu)s -->
    <record model="ir.ui.view" id="view_%(name_id)s_tree">
        <field name="name">%(name)s.tree</field>
        <field name="model">%(model)s</field>
        <field name="type">tree</field>
        <field name="arch" type="xml">
            <tree string="%(name)s" editable="top">
%(tree)s
            </tree>
        </field>
    </record>
    <!-- FIN VISTA TREE: %(menu)s -->

    <!-- VISTA PIVOT: %(menu)s -->
    <record model="ir.ui.view" id="view_%(name_id)s_pivot">
        <field name="name">%(name)s.tree</field>
        <field name="model">%(model)s</field>
        <field name="type">tree</field>
        <field name="arch" type="xml">
            <pivot string="%(name)s">
%(tree)s
            </pivot>
        </field>
    </record>
    <!-- FIN VISTA PIVOT: %(menu)s -->

    <!-- MODELO: %(name_en)s -->
    <record model="ir.actions.act_window" id="action_%(name_id)s">
        <field name="name">%(name_en)s</field>
        <field name="res_model">%(model)s</field>
        <field name="view_type">form</field>
        <field name="view_mode">%(mode)s</field>
    </record>
    <!-- FIN MODELO: %(name_en)s -->

    <!-- MENÚ SECUNDARIO: %(menu)s -->
    <menuitem name="%(menu)s" id="menu_%(name_id)s" action="action_%(name_id)s" parent="men_sec_%(key)s"/>
        """ % data
        return result

    def view_get(self, key):
        result = """<?xml version="1.0"?>
<odoo>

    <!-- MENÚ PRINCIPAL -->
    <menuitem name="%(name)s" id="men_pri_%(key)s"/>
    <!-- MENÚ SECUNDARIO -->
    <menuitem name="MENU %(name)s" id="men_sec_%(key)s" parent="men_pri_%(key)s"/>

""" % {'name': key.replace('.','_').upper(), 'key':key.replace('.','_').lower()}
        for sk in self.packages[key]:
            result += self.view_class_get(key, sk, self.klasses[key+'.'+sk])
        result += """
</odoo>"""
        return result

    def init_model_get(self):
        modelos = ""
        for key in self.packages.keys():
            modelos += 'from . import ' + key.replace('.','_') + '\n'
        return """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
\n\n%s""" % (modelos)

    def code_get(self, key):
        result = """# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
"""     
        for sk in self.packages[key]:
            cname = sk.replace('.','_')
            sk = key+"."+cname
            result += "class %s(models.Model):\n" % (cname,)
            result += "    _name = '%s'\n" % (sk.lower(),)
            if self.klasses[sk].comment:
                result += "    _description = '%s'\n" % (self.klasses[sk].comment,)
            
            parents = self.klasses[sk].parents
            if parents:
                result += "    _inherit = '"+parents[0].lower()+"'\n"
            templates = self.klasses[sk].templates
            if templates:
                result += "    _inherits = {'"+templates[0].lower()+"':'"+templates[0].lower()+"'}\n"
            result += "    #_rec_name = ''\n"
            default = {}
            #result += "    _columns = {\n"
            for sa,attr in self.klasses[sk].attributes :
                value = attr[2]
                if attr[3]:
                    value += ", help='%s'" % (attr[3].replace("'"," "),)
                attr_type = attr[0]
                result += "    %s = fields.%s(%s)\n" % (sa, attr_type, value)
            #result += "    }\n"
            if default:
                result += '    _defaults = {'
                for d in default:
                    result += "        '%s':lambda *args: '%s'\n" % (d, default[d])
                result += '    }'
            for so, op in self.klasses[sk].operations :
                pars = "self"
                for p in op[2] :
                    pars = pars + ", " + p[0]
                result+="    def %s(%s) :\n" % (so, pars)
                if op[4]: result+="        \"\"\" %s \"\"\"\n" % op[4]
                result+="        # returns %s\n" % (op[0], )
            result += "\n\n"
        return result

    def end_render(self) :
        module = self.data_get()['folder']
        zip = zipfile.ZipFile(self.filename, 'w')
        filewrite = {}
        filewrite.setdefault('__init__.py', self.init_get())
        filewrite.setdefault('__manifest__.py', self.terp_get())
        filewrite.setdefault('static/description/index.html', self.html_get())
        filewrite.setdefault('static/src/less/'+module+'.less', self.less_get())
        filewrite.setdefault('static/src/js/'+module+'.js', self.java_get())
        filewrite.setdefault('security/ir.model.access.csv', self.security_get())
        filewrite.setdefault('reports/'+module+'_reports.xml',self.report_get())
        filewrite.setdefault('reports/'+module+'_reports_view.xml',self.report_get())
        filewrite.setdefault('tests/__init__.py',self.init_test_get())
        filewrite.setdefault('tests/Test'+module+'.py', self.test_get())
        filewrite.setdefault('models/__init__.py',self.init_model_get())
        for key in self.packages.keys():           
            filewrite.setdefault('models/'+key.replace('.', '_')+'.py', self.code_get(key))
            filewrite.setdefault('views/'+key.replace('.', '_')+'_view.xml', self.view_get(key))   
        for name,datastr in filewrite.items():
            info = zipfile.ZipInfo(module+'/'+name)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 2175008768
            zip.writestr(info, datastr)
        zip.close()
        ObjRenderer.end_render(self)

dia.register_export ("SIACAF-GENERATOR-2019", "zip", ODOORenderer())
