# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
import datetime

from lxml import etree
from odoo import api, fields, models
from odoo.addons.presupuesto.utils.constantes import COD_SIN_PROYECTO
from odoo.addons.presupuesto.utils.model_utils import compute_default_codigo


class PeriodoCentroGestor(models.Model):
    _name = 'pre.periodocentrogestor'
    _description = 'Presupuesto - Perido - Centro Gestor'
    _rec_name = "centro_gestor_id"

    periodo_id = fields.Many2one('pre.periodo', string='Periodo', required=True)
    centro_gestor_id = fields.Many2one('pre.centrogestor', string='Centro gestor', required=True)
    state = fields.Selection([('1', 'Habilitado'), ('2', 'Cancelado')])

    _sql_constraints = [
        ('pre_cen_uq', 'unique(periodo_id, centro_gestor_id)',
         'El centro gestor solo puede pertenecer a un periodo una sola vez.'),
    ]

    def name_get(self):
        result = []
        for record in self:
            descripcion = f"{record.centro_gestor_id.codigo} " \
                          f"{record.centro_gestor_id.descripcion} - ( {record.periodo_id.anio} ) "
            result.append((record.id,  descripcion))
        return result


class CentroGestor(models.Model):
    _name = 'pre.centrogestor'
    _description = 'Presupuesto - Centro Gestor'
    _rec_name = 'codigo'
    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', compute='obtener_codigo', readonly=True, store=True, help='Código')
    descripcion = fields.Char('Descripcion', help='Descripcion', default='')
    estado = fields.Boolean('Estado', default=True, help='Estado')
    valor_ingreso = fields.Monetary('Ingreso', readonly=True, store=True, default=0.0, compute='calcular_ingreso', help='Ingreso Total')
    valor_gasto = fields.Monetary('Gasto', readonly=True, store=True, default=0.0, help='Valor del Gasto')

    unidad_operativa_id = fields.Many2one('ges.cat.cen.unidadoperativa', string='Unidad Operativa', required=True, help='Unidad Operativa del Presupuesto')
    unidad_gestion_id = fields.Many2one(related='unidad_operativa_id.unidad_gestion_id', store=False, readonly=False)
    unidad_cordinadora_id = fields.Many2one(related='unidad_gestion_id.unidad_cordinadora_id', store=False, readonly=False)
    udaf_id = fields.Many2one(related='unidad_cordinadora_id.udaf_id', store=False, readonly=False)
    ambito_id = fields.Many2one(related='udaf_id.ambito_id', store=False, readonly=False)

    def calcular_ingreso(self):
        pass

    @api.depends('unidad_operativa_id', 'ambito_id', 'udaf_id', 'unidad_cordinadora_id', 'unidad_gestion_id')
    def obtener_codigo(self):
        codigo = ''
        for record in self:
            if record.ambito_id:
                codigo = record.ambito_id.codigo
            if record.udaf_id:
                codigo += record.udaf_id.codigo
            if record.unidad_cordinadora_id:
                codigo += record.unidad_cordinadora_id.codigo
            if record.unidad_gestion_id:
                codigo += record.unidad_gestion_id.codigo
            if record.unidad_operativa_id:
                codigo += record.unidad_operativa_id.codigo
            record.codigo = codigo
        return True

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Periodo(models.Model):
    """
    Periodo activo de los presupuestos
    """
    _name = 'pre.periodo'
    _description = 'Presupuesto - Periodo'
    _rec_name = 'anio'

    anio = fields.Char("Año", required=True, default=datetime.date.today().year)
    descripcion = fields.Char("Descripcion", required=True,
                              default=lambda self: "PERIODO PRESUPUESTARIO " + str(datetime.date.today().year))
    activo = fields.Boolean("Activo", default=False, required=True)

    def obtener_fecha_inicio(self):
        date = datetime.date.today()
        return datetime.datetime(date.year, 1, 1)

    def obtener_fecha_fin(self):
        date = datetime.date.today()
        return datetime.datetime(date.year, 12, 31)

    fecha_inicio = fields.Date("Fecha inicio", default=obtener_fecha_inicio, required=True)
    fecha_fin = fields.Date("Fecha fin", default=obtener_fecha_fin, required=True)
    centro_gestor_ids = fields.Many2many("pre.centrogestor", relation="pre_periodocentrogestor", required=True,
                                         column1='periodo_id', column2='centro_gestor_id')

    _sql_constraints = [
        ('pre_pre_ani_uq', 'unique(anio)', 'El año del periodo debe ser unico.'),
        ('pre_pre_act_uq', 'unique(activo)', 'Solo puede haber un periodo activo.'),
    ]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.anio + ' - ' + record.descripcion))
        return result


class ObjetivoEstrategico(models.Model):
    _name = 'pre.pro.objetivoestrategico'
    _description = 'Presupuesto - Programacion  - Objetivo Estrategico'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True, default=lambda self: compute_default_codigo(self, 2),
                         help='Código de objetivo estrategico')

    anio = fields.Char(store=False, default=lambda self: self.obtener_perido_activo())
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', ondelete='cascade', string='Centro gestor',
                                       required=True, help='Periodo del centro gestor',
                                       domain="[('periodo_id.activo', '=', True)]")
    descripcion = fields.Char('Descripción', required=True)
    objetivo_operativo_ids = fields.One2many('pre.pro.objetivooperativo', 'objetivo_estrategico_id',
                                             string='Objetivos Operativos', help='Objetivos Operativos', ondelete='cascade')
      
    @api.onchange('objetivo_operativo_ids')
    def calcular_codigo(self):
        codigo = '01'
        if self.objetivo_operativo_ids:
            if len(self.objetivo_operativo_ids) > 1:
                codigo = str(int(self.objetivo_operativo_ids[-2].codigo) + 1)
            self.objetivo_operativo_ids[-1].codigo = codigo.zfill(2)

    def obtener_perido_activo(self):
        periodo = self.env['pre.periodo'].search([('activo', '=', True)])
        if periodo and len(periodo) == 1:
            return periodo.anio
        else:
            return '0000'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        view = super(ObjetivoEstrategico, self).fields_view_get(view_id, view_type, toolbar, submenu)
        # Verifica si el perido activo esta aprobado
        aprobado = self.env['pre.apr.aprobacionpresupuesto'].search_count([
            ('periodo_id.activo', '=', True)
        ])
        if aprobado == 1 and view_type in ['form', 'tree']:
            doc = etree.XML(view['arch'])
            for t in doc.xpath("//" + view_type):
                t.attrib['create'] = '0'
                t.attrib['edit'] = '0'
                t.attrib['delete'] = '0'
            view['arch'] = etree.tostring(doc)
        return view

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class ObjetivoOperativo(models.Model):
    _name = 'pre.pro.objetivooperativo'
    _description = 'Presupuesto - Programacion - Objetivo Operativo'
    _rec_name = 'codigo'

    @api.model
    def _default_codigo_operativo(self):
        numero = self._context.get('cod', 0)
        return str(numero+1).zfill(2)

    codigo = fields.Char('Código', required=True, default=_default_codigo_operativo, store=True)
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    objetivo_estrategico_id = fields.Many2one('pre.pro.objetivoestrategico', string='Objetivo Estratégico',
                                              required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class ProgramaInstitucional(models.Model):
    _name = 'pre.pro.programainstitucional'
    _description = 'Presupuesto - Programacion - Programa Institucional'
    _rec_name = 'codigo'

    anio = fields.Char(store=False, default=lambda self: self.obtener_perido_activo())
    codigo = fields.Char('Código', required=True, readonly=True, default=lambda self: compute_default_codigo(self, 3),
                         help='Codigo del producto institucional')
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro Gestor', required=True,
                                       help='Centro Gestor', domain="[('periodo_id.activo', '=', True)]")
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    producto_institucional_ids = fields.One2many('pre.pro.productoinstitucional', 'programa_institucional_id',
                                                 string='Productos Institucionales', help='Productos Institucionales')

    def obtener_perido_activo(self):
        periodo = self.env['pre.periodo'].search([('activo', '=', True)])
        if periodo and len(periodo) == 1:
            return periodo.anio
        else:
            return '0000'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        view = super(ProgramaInstitucional, self).fields_view_get(view_id, view_type, toolbar, submenu)
        # Verifica si el perido activo esta aprobado
        aprobado = self.env['pre.apr.aprobacionpresupuesto'].search_count([
            ('periodo_id.activo', '=', True)
        ])
        if aprobado == 1 and view_type in ['form', 'tree']:
            doc = etree.XML(view['arch'])
            for t in doc.xpath("//" + view_type):
                t.attrib['create'] = '0'
                t.attrib['edit'] = '0'
                t.attrib['delete'] = '0'
            view['arch'] = etree.tostring(doc)
        return view

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class ProductoInstitucional(models.Model):
    _name = 'pre.pro.productoinstitucional'
    _description = 'Presupuesto - Programacion - Producto Institucional'
    _rec_name = 'codigo'

    @api.model
    def _default_codigo(self):
        numero = self._context.get('cod', 0)
        return str(numero+1).zfill(3)

    codigo = fields.Char('Código', required=True, default=_default_codigo, store=True)
    descripcion = fields.Char('Descripción', required=True)
    programa_institucional_id = fields.Many2one('pre.pro.programainstitucional', string='Programa Institucional',
                                                required=True, help='Programa Institucional', ondelete='cascade')
    objetivo_operativo_id = fields.Many2one('pre.pro.objetivooperativo', string='Objetivo Operativo', required=True)

    @api.onchange('descripcion')
    def filtrar_objetivos(self):
        for record in self:
            if record.programa_institucional_id.centro_gestor_id:
                objetivos = self.env['pre.pro.objetivooperativo'].search([
                    ('objetivo_estrategico_id.centro_gestor_id', '=',
                     record.programa_institucional_id.centro_gestor_id.id)])
                domain = [('id', 'in', [obj.id for obj in objetivos])]
                return {'domain': {'objetivo_operativo_id': domain}}

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Proyecto(models.Model):
    _name = 'pre.pro.proyecto'
    _description = 'Presupuesto - Programacion - Proyecto'
    _rec_name = 'codigo'

    @api.model
    def _default_codigo_proyecto(self):
        listado = self.env[self._name].search([])
        numero = str(int(listado[-1].codigo_proyecto if listado else '-1') + 1)
        return numero.zfill(2)

    anio = fields.Char(store=False, related='periodo_id.anio')
    codigo = fields.Char('Código', compute='obtener_codigo', readonly=True, store=True, help='Código')
    tipo = fields.Selection([('SPY', 'Sin proyecto/programa'), ('PRY', 'Proyecto'), ('PRG', 'Programa')], string='Tipo',
                            default='PRY', required=True, help='Tipo de proyecto')
    periodo_id = fields.Many2one('pre.periodo', string='Periodo', required=True, store=True,
                                 domain=[('activo', '=', True)], default=lambda self: self.obtener_perido_activo())
    codigo_proyecto = fields.Char('Código del Proyecto', required=True, default=_default_codigo_proyecto,
                                  help='Codigo del Proyecto')
    descripcion_proyecto = fields.Char('Descripción Proyecto', required=True, help='Descripción del proyecto general')
    codigo_componente = fields.Char('Codigo Componente', required=True, default='00', help='Componente del proyecto')
    descripcion_componente = fields.Char('Descripción del Componente', required=True, default="SIN COMPONENTE ASIGNADO",
                                         help='Descripción de Componente')
    estado = fields.Boolean('Estado', default=True, help='Estado')

    actividad_ids = fields.One2many('pre.pro.actividad', 'proyecto_id')

    _sql_constraints = [
        ('pro_per_cod_uq', 'unique(periodo_id, codigo_proyecto, codigo_componente)',
         'Ya existe un proyecto con el mismo codigo.')
    ]

    @api.depends('codigo_proyecto', 'codigo_componente', 'anio', 'tipo')
    def obtener_codigo(self):
        for record in self:
            if record.tipo != 'SPY':
                anio = record.anio[2:] if record.anio else '00'
                record.codigo = anio + record.tipo + record.codigo_proyecto + record.codigo_componente
            else:
                record.codigo = COD_SIN_PROYECTO

    @api.onchange('tipo')
    def cambio_tipo(self):
        if self.tipo:
            if self.tipo == 'SPY':
                self.codigo_proyecto = "00"
                self.codigo_componente = "00"
                self.descripcion_proyecto = "SIN PROYECTO ASIGNADO"
                self.descripcion_componente = "SIN COMPONENTE ASIGNADO"
            else:
                self.codigo_proyecto = self._default_codigo_proyecto()
                self.codigo_componente = "00"
                self.descripcion_proyecto = ""
                self.descripcion_componente = "SIN COMPONENTE ASIGNADO"

    def obtener_perido_activo(self):
        periodo = self.env['pre.periodo'].search([('activo', '=', True)])
        if periodo and len(periodo) == 1:
            return periodo

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        view = super(Proyecto, self).fields_view_get(view_id, view_type, toolbar, submenu)
        # Verifica si el perido activo esta aprobado
        aprobado = self.env['pre.apr.aprobacionpresupuesto'].search_count([
            ('periodo_id.activo', '=', True)
        ])
        if aprobado == 1 and view_type in ['form', 'tree']:
            doc = etree.XML(view['arch'])
            for t in doc.xpath("//" + view_type):
                t.attrib['create'] = '0'
                t.attrib['edit'] = '0'
                t.attrib['delete'] = '0'
            view['arch'] = etree.tostring(doc)
        return view

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion_proyecto))
        return result


class Actvidad(models.Model):
    _name = 'pre.pro.actividad'
    _description = 'Presupuesto - Actvidad'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', store=True, default=lambda self: compute_default_codigo(self, 2),
                         help='Código de Programación')
    descripcion = fields.Char('Actividad', required=True)
    estado = fields.Boolean('Estado', default=True, help='Estado')
    anio = fields.Char(store=False, default=lambda self: self.obtener_perido_activo())
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro Gestor', required=True,
                                       help='Centro Gestor', domain="[('periodo_id.activo', '=', True)]")
    producto_institucional_id = fields.Many2one('pre.pro.productoinstitucional', string='Producto Institucional',
                                                help='Producto Institucional', required=True,)

    proyecto_id = fields.Many2one('pre.pro.proyecto', string='Proyecto', required=True, help='Proyecto')
    obra_tarea_ids = fields.One2many('pre.pro.obratarea', 'actividad_id', string='Obras y Tareas', required=True,
                                     help='Obras y Tareas')

    def obtener_perido_activo(self):
        periodo = self.env['pre.periodo'].search([('activo', '=', True)])
        if periodo and len(periodo) == 1:
            return periodo.anio
        else:
            return '0000'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        view = super(Actvidad, self).fields_view_get(view_id, view_type, toolbar, submenu)
        # Verifica si el perido activo esta aprobado
        aprobado = self.env['pre.apr.aprobacionpresupuesto'].search_count([
            ('periodo_id.activo', '=', True)
        ])
        if aprobado == 1 and view_type in ['form', 'tree']:
            doc = etree.XML(view['arch'])
            for t in doc.xpath("//" + view_type):
                t.attrib['create'] = '0'
                t.attrib['edit'] = '0'
                t.attrib['delete'] = '0'
            view['arch'] = etree.tostring(doc)
        return view

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class ObraTarea(models.Model):
    _name = 'pre.pro.obratarea'
    _description = 'Presupuesto - Programacion - ObraTarea'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', store=True, compute='obtener_codigo', help='Código')
    codigo_obra = fields.Char('Código Obra/Tarea', store=True, default='00', help='Código Obra o Tarea')
    tipo = fields.Selection([('O', 'Obra'), ('T', 'Tarea')], string='Tipo', default='T', required=True, help='Tipo de Actividad')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    actividad_id = fields.Many2one('pre.pro.actividad', 'Actividad', required=True, help='Actividad')

    @api.depends('codigo_obra', 'tipo', 'actividad_id')
    def obtener_codigo(self):
        for record in self:
            if 'codigo_actividad' in self._context:
                record.codigo = self._context['codigo_actividad']
            elif record.actividad_id:
                record.codigo = record.actividad_id.codigo
            if record.tipo:
                record.codigo += str(record.tipo)
            if record.codigo_obra:
                record.codigo += record.codigo_obra
            else:
                record.codigo = '00T00'

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result
