# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
from odoo import api, fields, models
from odoo.exceptions import ValidationError
import json
from lxml import etree
from odoo.addons.presupuesto.utils.constantes import COD_GRUPO_1, COD_GRUPO_5, COD_GRUPO_6, COD_GRUPO_9, COD_GRUPO_7, COD_GRUPO_8, COD_GRUPO_2, COD_GRUPO_3


def reset(self, inicio=1):
    i = 0
    for key, value in self._fields.items():
        if value.name not in models.MAGIC_COLUMNS:
            i += 1
            if i > inicio:
                setattr(self, key, getattr(self.env[self._name], key))


class Partida(models.Model):
    _name = 'pre.partida'
    _description = 'Presupuesto - Partida'
    _rec_name = 'codigo'

    currency_id = fields.Many2one('res.currency', "Currency")
    estado = fields.Boolean('Estado', default=True, help='Estado')
    valor_total = fields.Monetary('Valor Total', readonly=True, default=0.0, help='Total', compute='calcular_total', group_operator="sum")
    state = fields.Selection([('Formulado', 'Formulado'), ('Aprobado', 'Aprobado'), ('Liquidado', 'Liquidado')], default='Formulado', help='Estado')
    codigo = fields.Char('Código', compute='obtener_codigo', readonly=True, store=True, help='Codigo de Partida')
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro Gestor', required=True,
                                       help='Centro Gestor')
    tipo_id = fields.Many2one('ges.cat.fun.tipo', string='Tipo', required=True, help='Tipo de Cuenta/Item')

    producto_institucional_id = fields.Many2one('pre.pro.productoinstitucional', store=False, readonly=False, default=lambda self: self.actividad_id.producto_institucional_id)
    proyecto_id = fields.Many2one('pre.pro.proyecto', store=False, readonly=False, default=lambda self: self.actividad_id.proyecto_id)
    actividad_id = fields.Many2one('pre.pro.actividad', store=False, readonly=False, default=lambda self: self.obra_tarea_id.actividad_id)
    obra_tarea_id = fields.Many2one('pre.pro.obratarea', string='Obra y Tarea', help='Obra y Tarea')
    centro_costo = fields.Boolean('Centro de Costo', default=False, help='Centro de Costo')
    transferencia = fields.Boolean('Transferencia', default=False)
    comercializacion = fields.Boolean('Costo de comercialización', default=False)

    fuente_id = fields.Many2one('ges.cat.fun.fuente', string='Fuente', required=True, help=' Fuente ')
    organismo_id = fields.Many2one('ges.cat.fun.organismo', string='Organismo / Correlativo', required=True, help='Organismo y Correlativo')
    
    region_id = fields.Many2one('ges.cat.geo.region', store=False, readonly=False, required=True, default=lambda self: self.provincia_id.region_id)
    provincia_id = fields.Many2one('ges.cat.geo.provincia', store=False, readonly=False, required=True, default=lambda self: self.canton_id.provincia_id)
    canton_id = fields.Many2one('ges.cat.geo.canton', store=False, readonly=False, required=True, default=lambda self: self.canton_id)
    parroquia_id = fields.Many2one('ges.cat.geo.parroquia', string='Parroquia', required=True, help='Parroquia')
    
    presupuesto_ids = fields.One2many('pre.presupuesto', 'partida_id', string='Presupuestos', help='Presupuestos', required=True)
    presupuesto_ids_tree_view = fields.Html(compute='get_presupuesto_ids_list', string='Presupuestos - Item - Valor')

    def get_presupuesto_ids_list(self):
        for record in self:
            if record.presupuesto_ids:
                pre_disp = "<div><table style='width: 100%; display:table'>"
                for presupuesto in record.presupuesto_ids:
                    if record.codigo and presupuesto.codigo and presupuesto.item_id and presupuesto.valor \
                            and presupuesto.item_id.descripcion:
                        pre_disp += "<tr> <td style='width: 50%;'>" + presupuesto.codigo_completo + \
                                    "</td><td style='width: 40%;'>" + presupuesto.item_id.descripcion + \
                                    "</td><td style='width: 10%;'>" +str(presupuesto.valor) + "</td><tr>"
                record.presupuesto_ids_tree_view = pre_disp + "</table></div>"

    @api.depends(
        'centro_gestor_id',
        'tipo_id',
        'obra_tarea_id',
        'fuente_id',
        'organismo_id',
        'parroquia_id'
    )
    def obtener_codigo(self):
        codigo = ''
        for record in self:
            if record.centro_gestor_id:
                codigo += record.centro_gestor_id.centro_gestor_id.codigo + ' '
            if record.tipo_id:
                codigo += record.tipo_id.codigo + ' '
            if record.tipo_id.codigo == 'G' and record.obra_tarea_id:
                codigo += record.obra_tarea_id.actividad_id.producto_institucional_id.objetivo_operativo_id.\
                              objetivo_estrategico_id.codigo + record.obra_tarea_id.actividad_id.producto_institucional_id.objetivo_operativo_id.codigo + record.obra_tarea_id.actividad_id.producto_institucional_id.programa_institucional_id.codigo + record.obra_tarea_id.actividad_id.producto_institucional_id.codigo + ' ' + record.obra_tarea_id.actividad_id.proyecto_id.codigo + record.obra_tarea_id.actividad_id.codigo + record.obra_tarea_id.codigo+' '
            if record.fuente_id and record.organismo_id:
                codigo += record.fuente_id.codigo + record.organismo_id.codigo_organismo + record.organismo_id.codigo_correlativa + ' '
            if record.parroquia_id:
                codigo += record.parroquia_id.canton_id.provincia_id.region_id.codigo + record.parroquia_id.canton_id.provincia_id.codigo + record.parroquia_id.canton_id.codigo + record.parroquia_id.codigo + ' '
            record.codigo = codigo
    
    @api.onchange('centro_gestor_id')
    def filtrar_producto_institucional(self):
        reset(self, 6)
        if self.centro_gestor_id:
            producto_institucionales = self.env['pre.pro.productoinstitucional']\
                .search([('objetivo_operativo_id.objetivo_estrategico_id.centro_gestor_id', '=',
                          self.centro_gestor_id.id)])
            domain = [('id', 'in', [pro.id for pro in producto_institucionales])]
            return {'domain': {'producto_institucional_id': domain}}

    @api.onchange('tipo_id')
    def limpiar_tipo_id(self):
        reset(self, 7)

    @api.onchange('producto_institucional_id')
    def filtrar_proyecto(self):
        reset(self, 8)
        if self.producto_institucional_id:
            proyectos = self.env['pre.pro.actividad'].search([('producto_institucional_id', '=' , self.producto_institucional_id.id)])
            domain = [('id', 'in', [pro.proyecto_id.id for pro in proyectos])]
            return {'domain': {'proyecto_id': domain}}

    @api.onchange('proyecto_id')
    def _onchange_proyecto_id(self):
        reset(self, 9)

    @api.onchange('actividad_id')
    def _onchange_actividad_id(self):
        reset(self, 10)

    @api.onchange('obra_tarea_id')
    def _onchange_obra_tarea_id(self):
        reset(self, 11)

    @api.onchange('fuente_id')
    def _onchange_fuente_id(self):
        reset(self, 15)

    @api.onchange('organismo_id')
    def _onchange_organismo_id(self):
        reset(self, 16)

    @api.onchange('region_id')
    def _onchange_region_id(self):
        reset(self, 17)

    @api.onchange('provincia_id')
    def _onchange_provincia_id(self):
        reset(self, 18)

    @api.onchange('canton_id')
    def _onchange_canton_id(self):
        reset(self, 19)

    @api.onchange('parroquia_id')
    def _onchange_parroquia_id(self):
        reset(self, 20)

    @api.onchange('centro_costo', 'transferencia', 'comercializacion')
    def _onchange_centros(self):
        self.presupuesto_ids = False
        
    @api.onchange('presupuesto_ids')
    def calcular_total(self):
        for record in self:
            record.valor_total = 0
            for presupuesto in record.presupuesto_ids:
                record.valor_total += presupuesto.valor

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        view = super(Partida, self).fields_view_get(view_id, view_type, toolbar, submenu)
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


class Presupuesto(models.Model):
    _name = 'pre.presupuesto'
    _description = 'Presupuesto - Presupuesto'
    _rec_name = 'codigo_completo'

    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', compute='obtener_codigo', store=True, help='Codigo de Partida')
    codigo_completo = fields.Char('Código', store=True)
    descripcion = fields.Char('Descripción', help='Descripción')

    valor = fields.Monetary('Valor', required=True, help='Valor Asignado Presupuesto')
    # Valores que se van actualizando segun las transacciones
    valor_modificado = fields.Monetary('Valor modificado', default=0.0, readonly=True, help='Valor modificado')
    valor_codificado = fields.Monetary('Valor codificado', default=0.0, readonly=True, help='Valor codificado')
    valor_certificado = fields.Monetary('Valor certificado', default=0.0, readonly=False, help='Valor Certificado')
    valor_devengado = fields.Monetary('Valor devengado', default=0.0, readonly=True, help='Valor devengado')
    valor_persivido = fields.Monetary('Valor persivido', default=0.0, compute='calcular_valor_persivido', readonly=True, help='Valor persivido')
    valor_pagado = fields.Monetary('Valor pagado', default=0.0, readonly=True, help='Valor pagado')
    valor_comprometido = fields.Monetary('Valor comprometido', default=0.0, readonly=True, help='Valor comprometido')

    # Saldos calcualdos segun las transacciones
    saldo_comprometer = fields.Monetary('Saldo por comprometer', store=True, readonly=True, compute='modificar_saldo_comprometer')
    saldo_debengar = fields.Monetary('Saldo por debengar', store=True, readonly=True, default=0.0)
    partida_id = fields.Many2one('pre.partida', string='Partida', required=True, help='Partida', ondelete='cascade')
    item_id = fields.Many2one('ges.cat.cue.item', string='Item', required=True, help='Item Presupuestario')
    enlace_id = fields.Many2one('ges.cat.cue.enlace', string='Enlace P-C', help='Enlace P-C')
    certificado_ids = fields.One2many('pre.certificado', 'presupuesto_id', string='Certificados', help='Certificados')
    dominio_item_id = fields.Char(compute="_dominio_item_id", readonly=True, store=False, default=lambda self: self._dominio_item_id())
    
    @api.depends('item_id', 'partida_id', 'partida_id.proyecto_id', 'partida_id.centro_costo', 'partida_id.tipo_id', 'partida_id.transferencia', 'partida_id.comercializacion')
    def _dominio_item_id(self):
        for record in self:
            record.dominio_item_id = json.dumps(self.filtrar_items_consulta())
    
    def filtrar_items_consulta(self):
        domain = []
        for record in self:
            if record.partida_id.tipo_id.id == 1:
                domain = [('tipo_item_id', 'in', [COD_GRUPO_1, COD_GRUPO_2, COD_GRUPO_3]),('transaccional', '=', True)]
            else:
                if record.partida_id.proyecto_id.codigo == '000000000' and record.partida_id.centro_costo:
                    domain = [('tipo_item_id', 'in', [COD_GRUPO_6]),('transaccional', '=', True)]
                elif record.partida_id.proyecto_id.codigo == '000000000' and record.partida_id.transferencia:
                    domain = [('tipo_item_id', 'in', [COD_GRUPO_7, COD_GRUPO_8]),('transaccional', '=', True)]
                elif record.partida_id.proyecto_id.codigo == '000000000' and record.partida_id.comercializacion:
                    domain = [('tipo_item_id', 'in', [COD_GRUPO_5, COD_GRUPO_8]),('transaccional', '=', True)]
                elif record.partida_id.proyecto_id.codigo == '000000000':
                    domain = [('tipo_item_id', 'in', [COD_GRUPO_5, COD_GRUPO_8, COD_GRUPO_9]),('transaccional', '=', True)]
                elif record.partida_id.proyecto_id.codigo != '000000000':
                    domain = [('tipo_item_id', 'in', [COD_GRUPO_7, COD_GRUPO_8]),('transaccional', '=', True)]
        return domain
    
    @api.onchange('item_id')
    def _onchange_filtrar_enlace(self):
        domain= []
        if self.item_id and self.partida_id.tipo_id.id == 2:
            if self.partida_id.transferencia:
                codigo = 3
            elif self.partida_id.comercializacion:
                codigo = 5
            elif self.partida_id.centro_costo:
                codigo = 4
            elif self.partida_id.proyecto_id.codigo != '000000000' and self.partida_id.proyecto_id.tipo == 'PRY':
                codigo = 1
            elif self.partida_id.proyecto_id.codigo != '000000000' and self.partida_id.proyecto_id.tipo == 'PRG':
                codigo = 2
            else:
                codigo = 6
            enlaces = self.env['ges.cat.cue.plancuenta'].search([('item_debito_id','=',self.item_id.id), ('enlace_id.tipo_proyecto_id','=', codigo)])
            domain = [('id', 'in', [enlace.enlace_id.id for enlace in enlaces])]
        return {'domain': {'enlace_id': domain}}
        
    @api.depends('item_id', 'enlace_id')
    def obtener_codigo(self):
        codigo = ''
        for record in self:
            if record.item_id:
                codigo = str(record.item_id.codigo).replace('.','') + ' '
            if record.enlace_id:
                codigo += record.enlace_id.codigo
            record.codigo = codigo

    @api.depends('valor')
    def modificar_saldo_comprometer(self):
        for record in self:
            record.saldo_comprometer = record.valor
            record.codigo_completo = str(record.partida_id.codigo) + ' ' + str(record.codigo)
            print(record.codigo_completo)

    @api.constrains('valor', 'codigo_completo')
    def _check_valor(self):
        for record in self:
            if record.valor <= 0.0:
                raise ValidationError("El campor valor del certificado debe mayor que 0.0")
            if record.codigo_completo:
                total_items = self.env['pre.presupuesto'].search_count([('codigo_completo','=', record.codigo_completo)])
                if total_items > 1:
                    raise ValidationError("Existe un presupuesto con la misma estructura")
        
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.item_id.descripcion))
        return result
    
    def calcular_valor_modificado(self):
        pass

    def calcular_valor_codificado(self):
        pass
    
    def calcular_valor_certificado(self):
        pass
    
    def calcular_valor_devengado(self):
        pass
    
    def calcular_valor_persivido(self):
        pass
    
    def calcular_valor_pagado(self):
        pass
    
    def calcular_valor_comprometido(self):
        pass
    
    def calcular_saldo(self):
        pass
