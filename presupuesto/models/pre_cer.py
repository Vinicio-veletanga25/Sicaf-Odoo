# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
# Install https://odoo-community.org/shop/product/web-domain-field-4368?page=5&version=12
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from num2words import num2words

from odoo.addons.presupuesto.utils.constantes import COD_GRUPO_7, COD_SIN_PROYECTO, COD_GRUPO_9, COD_GRUPO_6, \
    COD_GRUPO_5, COD_GRUPO_8, COD_REG_COM, COD_MOV_GASTO, COD_GAS_SUE, COD_GAS_OGA, COD_GAS_BYE, COD_REG_DEV, \
    COD_MOV_NOR, COD_TIP_EGR, EST_APROBADO, COD_MOV_RPA, COD_MOV_RTO, COD_GRUPO_5314, COD_GRUPO_5315, \
    COD_GRUPO_6315, COD_GRUPO_7314, COD_GRUPO_7315, COD_GRUPO_6314, COD_GRUPO_71, COD_GRUPO_51, COD_GRUPO_61, \
    COD_GRUPO_84
from odoo.addons.presupuesto.utils.model_utils import compute_default_codigo


class Certificacion(models.Model):
    _name = 'pre.certificacion'
    _description = 'Presupuesto - Certificacion Cabecera'
    _rec_name = 'codigo'

    currency_id = fields.Many2one('res.currency', "Currency")
    numero = fields.Char('Numero', readonly=True, store=False, compute='obtener_numero')
    codigo = fields.Char('Código', required=True, help='Código del certificado', readonly=False,
                         default=lambda self: compute_default_codigo(self, 3))
    fecha = fields.Date('Fecha', required=True, default=fields.Date.today, help='Fecha')
    descripcion = fields.Text('Descripción', help='Descripción', required=True)
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro gestor', required=True,
                                       help='Periodo del centro gestor',
                                       domain="[('periodo_id.activo', '=', True)]")
    documento_habilitante = fields.Char('Documento habilitante', required=True, help='Documento habilitante')
    fecha_documento = fields.Date('Fecha docuemento', required=True, help='Fecha del docuemento')
    tipo_presupuesto_id = fields.Many2one('ges.cat.fun.tipo', string='Tipo presupuesto', required=True,
                                          help='Tipo de Cuenta/Item')

    # Atributos de relacion
    clase_registro_id = fields.Many2one(related="clase_rmg.clase_registro_id", string='Clase registro', required=True,
                                        store=False, readonly=False, help='Clase de registro')
    clase_movimiento_id = fields.Many2one(related="clase_rmg.clase_modificacion_id", string='Clase movimiento',
                                          required=True, store=False, readonly=False, help='Clase de movimiento')
    clase_gasto_id = fields.Many2one(related='clase_rmg.clase_gasto_id', string='Clase gasto', required=True,
                                     store=False, readonly=False, help='Clase de gasto')
    clase_rmg = fields.Many2one('con.gas.clasermg', required=True)

    tipo_certificacion_id = fields.Many2one(related="clase_tipo_documento_id.tipo_certificacion_id", required=True,
                                            readonly=False, store=False, string='Tipo certificacion',
                                            help='Tipo de Certificacion')
    tipo_documento_id = fields.Many2one(related="clase_tipo_documento_id.tipo_documento_id", string='Tipo documento',
                                        required=True, store=False, readonly=False, help='Tipo de Documento')
    clase_documento_id = fields.Many2one(related='clase_tipo_documento_id.clase_documento_id', string='Clase documento',
                                         required=True, store=False, readonly=False, help='Clase de documento')
    clase_tipo_documento_id = fields.Many2one('pre.cat.clasetipodocumento', required=True)

    unidad_id = fields.Many2one('ges.rrhh.planificacion', string="Unidad", required=True)

    nivel_id = fields.Many2one('ges.rrhh.planificacion', store=False, string="Nivel", required=True,
                               readonly=False, default=lambda self: self.unidad_id.nivel_padre_id)
    proceso_id = fields.Many2one('ges.rrhh.planificacion', store=False, string="Proceso", required=True,
                                 readonly=False, default=lambda self: self.nivel_id.nivel_padre_id)

    valor_total = fields.Monetary('Valor Total', help='Valor total', required=True, readonly=False, store=True)
    certificacion_id = fields.Many2one("pre.certificacion", string="Certificacion")

    certificado_ids = fields.One2many('pre.certificado', 'certificacion_id', string='Certificados', required=True,
                                      help='Items Certificados')
    certificado_ingreso_egreso_ids = fields.One2many('pre.certificado', 'certificacion_id', string='Certificados',
                                                     required=True, help='Items Certificados', store=False,
                                                     default=lambda self: self.certificado_ids)
    certificado_detalles = fields.One2many(related="certificado_ingreso_egreso_ids", string="Detalles", store=False)

    state = fields.Selection([('registrado', 'REGISTRADO'), ('solicitado', 'SOLICITADO'), ('aprobado', 'APROBADO')])

    # Atributos de calculo
    is_tipo_egr = fields.Boolean(store=False, default=lambda self: self.tipo_presupuesto_id.codigo == COD_TIP_EGR)
    is_lleno = fields.Boolean(store=False, default=False)
    is_certificado = fields.Boolean(store=False, default=True)
    agregar_inline = fields.Boolean(store=False, default=False)
    valor_total_texto = fields.Char(store=False, readonly=True, compute="total_en_texto")
    cambios_fiels = [[None, None], [None, None], [None, None]]

    @api.depends('fecha', 'codigo')
    def obtener_numero(self):
        numero = ''
        for record in self:
            if record.fecha:
                numero += str(record.fecha.year) + ' - '
            if record.codigo:
                numero += record.codigo
        self.numero = numero

    @api.depends('valor_total')
    def total_en_texto(self):
        for record in self:
            if record.valor_total:
                record.valor_total_texto = num2words(record.valor_total, lang='es').title().upper()
            else:
                record.valor_total_texto = False

    def cambiar_solicitado(self):
        self.state = "solicitado"

    def cambiar_aprobado(self):
        self.state = "aprobado"
        # actualiza los saldos por comprometer
        for certificado in self.certificado_ids:
            presupuesto = certificado.presupuesto_id
            saldo_comprometer = presupuesto.valor_codificado - certificado.valor_certificado - \
                                presupuesto.valor_comprometido
            presupuesto.update({
                'valor_codificado': certificado.valor_certificado,
                'saldo_comprometer': round(saldo_comprometer, 2)
            })

    @api.onchange('centro_gestor_id', 'tipo_presupuesto_id', 'clase_gasto_id', 'clase_documento_id', 'fecha_documento',
                  'documento_habilitante', 'unidad_id')
    def cambio_descripcion(self):
        domain = {}
        if self.centro_gestor_id:
            domain['tipo_presupuesto_id'] = []
            self.descripcion = "CERTIFICACIÓN PRESUPUESTARIA.- "
        if self.tipo_presupuesto_id:
            self.is_tipo_egr = self.tipo_presupuesto_id.codigo == COD_TIP_EGR
            domain['clase_registro_id'] = []
        if self.clase_gasto_id:
            domain['tipo_certificacion_id'] = []
        if self.fecha_documento:
            if self.fecha_documento > self.fecha:
                self.fecha_documento = False
                raise ValidationError("La fecha del documento supera la fecha actual.")
        if self.clase_documento_id and self.documento_habilitante and self.fecha_documento:
            domain['proceso_id'] = [('nivel_padre_id', '=', None)]
            # hablita el agregar inline
            if self.unidad_id:
                self.agregar_inline = True
            else:
                self.agregar_inline = False
        else:
            self.agregar_inline = False
        return {'domain': domain}

    @api.onchange('tipo_certificacion_id', 'tipo_documento_id', 'clase_documento_id')
    def filtro_tipo_certificado(self):
        if self.tipo_certificacion_id:
            id_tipo_certificado = self.tipo_certificacion_id.id
            if self.cambios_fiels[0][0] and self.cambios_fiels[0][0] != id_tipo_certificado:
                self.tipo_documento_id = False
                self.clase_documento_id = False
            self.cambios_fiels[0][0] = id_tipo_certificado
        if self.tipo_documento_id:
            id_tipo_documento = self.tipo_documento_id.id
            if self.cambios_fiels[0][1] and self.cambios_fiels[0][1] != id_tipo_documento:
                self.clase_documento_id = False
            self.cambios_fiels[0][1] = id_tipo_documento
        if self.tipo_certificacion_id and self.tipo_documento_id and self.clase_documento_id:
            id_tipo_certificado = self.tipo_certificacion_id.id
            id_tipo_docuemnto = self.tipo_documento_id.id
            id_clase_documento = self.clase_documento_id.id
            self.clase_tipo_documento_id = self.env['pre.cat.clasetipodocumento'].search([
                ['tipo_certificacion_id', '=', id_tipo_certificado],
                ['tipo_documento_id', '=', id_tipo_docuemnto],
                ['clase_documento_id', '=', id_clase_documento]])

    @api.onchange('clase_registro_id', 'clase_movimiento_id', 'clase_gasto_id')
    def filtro_clase_registro(self):
        if self.clase_registro_id:
            id_clase_registro = self.clase_registro_id.id
            if self.cambios_fiels[1][0] and self.cambios_fiels[1][0] != id_clase_registro:
                self.clase_movimiento_id = False
                self.clase_gasto_id = False
            self.cambios_fiels[1][0] = id_clase_registro
        if self.clase_movimiento_id:
            id_clase_movimiento = self.clase_movimiento_id.id
            if self.cambios_fiels[1][1] and self.cambios_fiels[1][1] != id_clase_movimiento:
                self.clase_gasto_id = False
            self.cambios_fiels[1][1] = id_clase_movimiento
        if self.clase_registro_id and self.clase_movimiento_id and self.clase_gasto_id:
            id_clase_registro = self.clase_registro_id.id
            id_clase_movimiento = self.clase_movimiento_id.id
            id_clase_gasto = self.clase_gasto_id.id
            self.clase_rmg = self.env['con.gas.clasermg'].search([
                ['clase_registro_id', '=', id_clase_registro],
                ['clase_modificacion_id', '=', id_clase_movimiento],
                ['clase_gasto_id', '=', id_clase_gasto]])

    @api.onchange('proceso_id', 'nivel_id')
    def filtro_proceso(self):
        if self.proceso_id:
            id_proceso = self.proceso_id.id
            if self.cambios_fiels[2][0] and self.cambios_fiels[2][0] != id_proceso:
                self.nivel_id = False
                self.unidad_id = False
            self.cambios_fiels[2][0] = id_proceso
        if self.nivel_id:
            id_nivel = self.nivel_id.id
            if self.cambios_fiels[2][1] and self.cambios_fiels[2][1] != id_nivel:
                self.unidad_id = False
            self.cambios_fiels[2][1] = id_nivel

    @api.onchange('clase_movimiento_id')
    def cambio_clase_moviento(self):
        if self.clase_movimiento_id:
            cod_clase_mov = self.clase_movimiento_id.clase_modificacion
            if cod_clase_mov == COD_MOV_RPA:
                self.is_certificado = False
                ## Certificacion con comprometido o liquidacion
                self.env.cr.execute('''
                    select cert.id, count(com.id)
                    from pre_certificacion cert
                        join pre_certificado cer on cert.id = cer.certificacion_id
                        left join pre_cer_comprometido com on cer.id = com.certificado_id
                    group by cert.id
                    having count(com.id) > 0
                ''')
                con_comprometidos = [cert[0] for cert in self.env.cr.fetchall()]
                # Falta consulta liquidcion
                con_liquidaciones = []
                # union de ids certificados
                certificados = set(con_comprometidos).union(con_liquidaciones)
                return {
                    'domain': {'certificacion_id': [('id', 'in', list(certificados))]}
                }
            elif cod_clase_mov == COD_MOV_RTO:
                self.is_certificado = False
                ## Certificacion sin comprometido o liquidacion
                self.env.cr.execute('''
                    select cert.id, count(com.id)
                    from pre_certificacion cert
                        join pre_certificado cer on cert.id = cer.certificacion_id
                        left join pre_cer_comprometido com on cer.id = com.certificado_id
                    group by cert.id
                    having count(com.id) = 0
                ''')
                sin_comprometidos = [cert[0] for cert in self.env.cr.fetchall()]
                # Falta consulta liquidcion
                sin_liquidaciones = []
                # union de ids certificados
                certificados = set(sin_comprometidos).union(sin_liquidaciones)
                return {
                    'domain': {'certificacion_id': [('id', 'in', list(certificados))]}
                }
            else:
                self.is_certificado = True
        else:
            self.is_certificado = True

    @api.onchange('certificado_ids')
    def cambio_certificados(self):
        self.valor_total = 0
        for certificado in self.certificado_ids:
            if not certificado.incorrecto:
                if certificado.valor_certificado <= 0.0:
                    certificado.incorrecto = True
            self.valor_total += certificado.valor_certificado
        self.is_lleno = len(self.certificado_ids) > 0
        if self.is_lleno:
            self.total_en_texto()
        # Agrega los items filtrados
        self.certificado_ingreso_egreso_ids = self.certificado_ids

    @api.onchange('certificado_ingreso_egreso_ids')
    def cambio_ingreos_egresos(self):
        certificados = self.certificado_ids
        if len(self.certificado_ingreso_egreso_ids) < len(certificados):
            eliminados = list(set(certificados.presupuesto_id.ids)
                              .difference(self.certificado_ingreso_egreso_ids.presupuesto_id.ids))
            self.certificado_ids = certificados.filtered(lambda ref: ref.presupuesto_id.id not in eliminados)
        else:
            self.certificado_ids = certificados.union(self.certificado_ingreso_egreso_ids)
        # Verifica si algun registor esta incorrecto
        for certificado in self.certificado_ingreso_egreso_ids:
            if not certificado.incorrecto:
                if certificado.valor_certificado <= 0.0:
                    certificado.incorrecto = True

    @api.constrains('certificado_ids', 'fecha_documento')
    def verificar_campos(self):
        for record in self:
            if record.fecha_documento > record.fecha:
                raise ValidationError("La fecha del documento supera la fecha actual.")
            if not len(record.certificado_ids):
                raise ValidationError("Debe certificar almenos un item presupuestario.")
            for certificado in record.certificado_ids:
                if certificado.valor_certificado <= 0.0:
                    raise ValidationError("No puede certificar items con valores de $0.0")
                elif certificado.valor_certificado > certificado.saldo_comprometer:
                    raise ValidationError("No puede certificar items con valores mayores al saldo por comprometer.")

    @api.model
    def create(self, vals_list):
        # Reobtiene el codigo de la certificacion
        vals_list['state'] = 'registrado'
        vals_list['codigo'] = compute_default_codigo(self, 3)
        if vals_list.get('certificado_ingreso_egreso_ids'):
            del vals_list['certificado_ingreso_egreso_ids']
        return super(Certificacion, self).create(vals_list)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Certificado(models.Model):
    _name = 'pre.certificado'
    _description = 'Presupuesto - Certificado Detalle'
    _rec_name = 'presupuesto_id'

    currency_id = fields.Many2one('res.currency', "Currency")
    centro_gestor_id = fields.Many2one("pre.periodocentrogestor", store=False,
                                       default=lambda self: self.certificacion_id.centro_gestor_id)
    presupuesto_id = fields.Many2one('pre.presupuesto', string='Presupuesto', required=True, help='Presupuesto')
    item_id = fields.Many2one(related="presupuesto_id.item_id", store=False, string='Presupuesto',
                              help='Item presupuestario', required=True, readonly=False)
    enlace_id = fields.Many2one(related="presupuesto_id.enlace_id", store=False, string='Enlace PC', help='Enlace PC')
    certificacion_id = fields.Many2one('pre.certificacion', string='Certificacion', ondelete='cascade')
    valor_certificado = fields.Monetary("Valor Certificado", required=True)
    saldo_certificado = fields.Monetary("Saldo Certificado", required=True)
    saldo_comprometer = fields.Monetary("Saldo Comprometer", required=True)

    # Producto y proyecto
    producto_institucional_id = fields \
        .Many2one(store=False, readonly=False, help="Producto institucional",
                  related='presupuesto_id.partida_id.obra_tarea_id.actividad_id.producto_institucional_id')
    proyecto_id = fields \
        .Many2one(store=False, readonly=False, help="Proeycto institucional",
                  related='presupuesto_id.partida_id.obra_tarea_id.actividad_id.proyecto_id')

    # Obra y tarea
    obra_tarea_id = fields.Many2one(related='presupuesto_id.partida_id.obra_tarea_id', store=False, readonly=False,
                                    help='Obra y Tarea')
    actividad_id = fields.Many2one(related='presupuesto_id.partida_id.obra_tarea_id.actividad_id', store=False, readonly=False,
                                   help='Actividad')

    # Fuente
    fuente_id = fields.Many2one(related='presupuesto_id.partida_id.fuente_id', string='Fuente', help=' Fuente',
                                store=False, required=True, readonly=False)
    organismo_id = fields.Many2one(related='presupuesto_id.partida_id.organismo_id', string='Organismo / Correlativo',
                                   help='Organismo y Correlativo', store=False, required=True, readonly=False)

    # Area funcional
    parroquia_id = fields.Many2one(related='presupuesto_id.partida_id.parroquia_id', string='Parroquia',
                                   store=False, help='Parroquia', required=True, readonly=False)
    canton_id = fields.Many2one(related='presupuesto_id.partida_id.parroquia_id.canton_id', store=False,
                                required=True, readonly=False)
    provincia_id = fields.Many2one(related='presupuesto_id.partida_id.parroquia_id.canton_id.provincia_id',
                                   store=False, required=True, readonly=False)
    region_id = fields.Many2one(related='presupuesto_id.partida_id.parroquia_id.canton_id.provincia_id.region_id',
                                store=False, required=True, readonly=False)

    # Atributos de vista
    cod_centro_gestor = fields.Char(related="centro_gestor_id.centro_gestor_id.codigo", store=False)
    cod_tipo_presupuesto = fields.Char(related="presupuesto_id.partida_id.tipo_id.codigo", store=False)
    cod_producto = fields.Char("PI", store=False, compute="compose_codigo_producto")
    cod_proyecto = fields.Char("PRY", store=False, compute="compose_codigo_proyecto")
    cod_fondo = fields.Char("FON", store=False, compute="compose_codigo_fondo")
    cod_area_funcional = fields.Char("AF", store=False, compute="compose_area_funcional")
    cod_item = fields.Char(related="presupuesto_id.item_id.codigo", store=False)
    cod_enlace_pc = fields.Char(related="presupuesto_id.enlace_id.codigo", store=False)
    denominacion = fields.Char(related="presupuesto_id.item_id.descripcion", store=False)

    denominacion_producto = fields.Char(related="producto_institucional_id.descripcion", store=False)
    denominacion_proyecto = fields.Char(related="proyecto_id.descripcion_proyecto", store=False)
    denominacion_item = fields.Char(related="presupuesto_id.item_id.item_padre_id.item_padre_id.descripcion", store=False)

    is_tipo_egr = fields.Boolean(store=False,
                                 default=lambda self: self.certificacion_id.tipo_presupuesto_id.codigo == COD_TIP_EGR)
    # Atributos de calculo
    incorrecto = fields.Boolean(store=False)
    cambios_fiels = [[None, None, None, None],
                     [None, None],
                     [None, None, None, None]]

    _sql_constraints = [
        ('cer_pre_uk', 'unique (certificacion_id, presupuesto_id)',
         'No puede certificar el mismo item dos veces en la misma certificacion'),
    ]

    @api.depends('producto_institucional_id')
    def compose_codigo_producto(self):
        self.cod_producto = ""
        for record in self:
            if record.producto_institucional_id:
                producto = record.producto_institucional_id
                programa = producto.programa_institucional_id
                objetivo_op = producto.objetivo_operativo_id
                objetivo_es = objetivo_op.objetivo_estrategico_id
                record.cod_producto += objetivo_es.codigo
                record.cod_producto += objetivo_op.codigo
                record.cod_producto += programa.codigo
                record.cod_producto += producto.codigo

    @api.depends('obra_tarea_id', 'proyecto_id', 'actividad_id')
    def compose_codigo_proyecto(self):
        self.cod_proyecto = ""
        for record in self:
            if record.proyecto_id:
                record.cod_proyecto += record.proyecto_id.codigo
            if record.obra_tarea_id:
                record.cod_proyecto += record.obra_tarea_id.codigo

    @api.depends('fuente_id', 'organismo_id')
    def compose_codigo_fondo(self):
        self.cod_fondo = ""
        for record in self:
            if record.fuente_id:
                record.cod_fondo += record.fuente_id.codigo
            if record.organismo_id:
                record.cod_fondo += record.organismo_id.codigo

    @api.depends('region_id', 'provincia_id', 'canton_id', 'parroquia_id')
    def compose_area_funcional(self):
        self.cod_area_funcional = ""
        for record in self:
            if record.region_id:
                record.cod_area_funcional += record.region_id.codigo
            if record.provincia_id:
                record.cod_area_funcional += record.provincia_id.codigo
            if record.canton_id:
                record.cod_area_funcional += record.canton_id.codigo
            if record.parroquia_id:
                record.cod_area_funcional += record.parroquia_id.codigo

    @api.onchange('certificacion_id')
    def cambio_certificacion(self):
        domain = {}
        if self.certificacion_id:
            # Agrega los datos de validacion
            self.is_tipo_egr = self.certificacion_id.is_tipo_egr
            self.centro_gestor_id = self.certificacion_id.centro_gestor_id
            self.cod_tipo_presupuesto = self.certificacion_id.tipo_presupuesto_id.codigo
            # Valida si se mantiene al estructura
            if self._context.get('manter_estructura', False):
                self.agregar_estructura()
            seleccionado = self.certificacion_id.certificado_ingreso_egreso_ids.presupuesto_id.ids
            # Obtiene las partidas aprobadas
            partidas = self.env['pre.partida'] \
                .search([('centro_gestor_id', '=', self.centro_gestor_id.id),
                         ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                         ('state', '=', EST_APROBADO)])
            # Agrega los filtros del producto
            domain['producto_institucional_id'] = \
                [('id', 'in', partidas.obra_tarea_id.actividad_id.producto_institucional_id.ids)]
            # Agrega el filtro de presupuesto
            domain['presupuesto_id'] = [('id', 'not in', seleccionado),
                                        ('partida_id.centro_gestor_id', '=', self.centro_gestor_id.id),
                                        ('partida_id.tipo_id', '=', self.cod_tipo_presupuesto),
                                        ('partida_id.obra_tarea_id', '=', self.obra_tarea_id.id),
                                        ('partida_id.organismo_id', '=', self.organismo_id.id),
                                        ('partida_id.fuente_id', '=', self.fuente_id.id),
                                        ('partida_id.parroquia_id', '=', self.parroquia_id.id),
                                        ('partida_id.state', '=', EST_APROBADO)]
            domain_item = []
            if self.certificacion_id.clase_registro_id:
                cod_reg = self.certificacion_id.clase_registro_id.clase_registro
                if cod_reg == COD_REG_COM:
                    cod_mov = self.certificacion_id.clase_movimiento_id.clase_modificacion
                    if cod_mov in COD_MOV_GASTO:
                        cod_gas = self.certificacion_id.clase_gasto_id.clase_gasto
                        if cod_gas == COD_GAS_BYE:
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_84 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_5314 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_5315 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_6314 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_6315 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_7314 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_7315 + ".%"))
                        elif cod_gas == COD_GAS_SUE:
                            domain_item.append("|")
                            domain_item.append("|")
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_71 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_51 + ".%"))
                            domain_item.append(('item_id.codigo', 'like', COD_GRUPO_61 + ".%"))
                        elif cod_gas == COD_GAS_OGA:
                            domain_item.append(('item_id.tipo_item_id.codigo', '!=', COD_GRUPO_9))
                elif cod_reg == COD_REG_DEV:
                    cod_mov = self.certificacion_id.clase_movimiento_id.clase_modificacion
                    if cod_mov == COD_MOV_NOR:
                        cod_gas = self.certificacion_id.clase_gasto_id.clase_gasto
                        if cod_gas == COD_GAS_OGA:
                            domain_item.append(('item_id.tipo_item_id.codigo', '=', COD_GRUPO_9))

            if self.proyecto_id.codigo == COD_SIN_PROYECTO:
                domain_item.append(('item_id.tipo_item_id.codigo', 'in', [COD_GRUPO_5, COD_GRUPO_6, COD_GRUPO_9]))
            else:
                domain_item.append(('item_id.tipo_item_id.codigo', 'in', [COD_GRUPO_7, COD_GRUPO_8]))

            domain['presupuesto_id'] += domain_item
        else:
            self.producto_institucional_id = False
            domain['producto_institucional_id'] = [('id', '=', None)]
        # Retorna el dominio del producto
        return {'domain': domain}

    def agregar_estructura(self):
        seleccionados = self.certificacion_id.certificado_ingreso_egreso_ids
        if len(seleccionados) >= 2:
            ultimo = seleccionados[-2]
            self.producto_institucional_id = ultimo.producto_institucional_id
            self.proyecto_id = ultimo.proyecto_id
            self.actividad_id = ultimo.actividad_id
            self.obra_tarea_id = ultimo.obra_tarea_id
            self.fuente_id = ultimo.fuente_id
            self.organismo_id = ultimo.organismo_id
            self.region_id = ultimo.region_id
            self.provincia_id = ultimo.provincia_id
            self.canton_id = ultimo.canton_id
            self.parroquia_id = ultimo.parroquia_id

    @api.onchange('producto_institucional_id')
    def cambio_producto(self):
        domain_proyecto = {}
        if self.producto_institucional_id:
            producto_id = self.producto_institucional_id.id
            # Cambia los fields
            if self.cambios_fiels[0][0] != producto_id or \
                    (self.cambios_fiels[0][0] == producto_id and not self.proyecto_id):
                if self.cambios_fiels[0][1]:
                    self.proyecto_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id.producto_institucional_id', '=',
                              self.producto_institucional_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros del proyecto
                domain_proyecto['proyecto_id'] = [('id', 'in', partidas.obra_tarea_id.actividad_id.proyecto_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[0][0] = producto_id
        else:
            self.proyecto_id = False
            domain_proyecto['proyecto_id'] = [('id', '=', None)]
        # Retorna el domain del proyecto
        return {'domain': domain_proyecto}

    @api.onchange('proyecto_id')
    def cambio_proyecto(self):
        domain_actividad = {}
        if self.proyecto_id:
            proyecto_id = self.proyecto_id.id
            # Cambia los fields
            if self.cambios_fiels[0][1] != proyecto_id or \
                    (self.cambios_fiels[0][1] == proyecto_id and not self.actividad_id):
                if self.cambios_fiels[0][2]:
                    self.actividad_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id.proyecto_id', '=', proyecto_id),
                             ('obra_tarea_id.actividad_id.producto_institucional_id', '=',
                              self.producto_institucional_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega el filtro de actividades
                domain_actividad['actividad_id'] = [('id', 'in', partidas.obra_tarea_id.actividad_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[0][1] = proyecto_id
        else:
            self.actividad_id = False
            domain_actividad['actividad_id'] = [('id', '=', None)]
        # Retorna el domain de la actividad
        return {'domain': domain_actividad}

    @api.onchange('actividad_id')
    def cambio_actividad(self):
        domain_obra_tarea = {}
        if self.actividad_id:
            actividad_id = self.actividad_id.id
            # Cambia los fields
            if self.cambios_fiels[0][2] != actividad_id or \
                    (self.cambios_fiels[0][2] == actividad_id and not self.obra_tarea_id):
                self.obra_tarea_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id', '=', actividad_id),
                             ('obra_tarea_id.actividad_id.proyecto_id', '=', self.proyecto_id.id),
                             ('obra_tarea_id.actividad_id.producto_institucional_id', '=',
                              self.producto_institucional_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega el filtro de actividades
                domain_obra_tarea['obra_tarea_id'] = [('id', 'in', partidas.obra_tarea_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[0][2] = actividad_id
        else:
            self.obra_tarea_id = False
            domain_obra_tarea['obra_tarea_id'] = [('id', '=', None)]
        # Retorna el domain de la obra y tarea
        return {'domain': domain_obra_tarea}

    @api.onchange('obra_tarea_id')
    def cambio_obra_tarea(self):

        def obtener_fuentes(obra_tarea_id):
            """
            Metodoque obtiene las uentes existentes
            """
            if obra_tarea_id:
                self.fuente_id = False
            # Obtiene las partidas aprobadas
            partidas = self.env['pre.partida'] \
                .search([('obra_tarea_id', '=', obra_tarea_id),
                         ('centro_gestor_id', '=', self.centro_gestor_id.id),
                         ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                         ('state', '=', EST_APROBADO)])
            # Agrega los filtros de la fuente
            return [('id', 'in', partidas.fuente_id.ids)]

        domain_fuente = {}
        if self.obra_tarea_id:
            obra_tarea_id = self.obra_tarea_id.id
            # Cambia los fields
            if self.cambios_fiels[0][3] != obra_tarea_id or \
                    (self.cambios_fiels[0][3] == obra_tarea_id and not self.fuente_id):
                domain_fuente['fuente_id'] = obtener_fuentes(obra_tarea_id)
            # Agrega los datos de estructura
            self.cambios_fiels[0][3] = obra_tarea_id
        else:
            if not self.is_tipo_egr:
                domain_fuente['fuente_id'] = obtener_fuentes(None)
            else:
                self.fuente_id = False
                domain_fuente['fuente_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_fuente}

    @api.onchange('fuente_id')
    def cambio_fuente(self):
        domain_organismo = {}
        if self.fuente_id:
            fuente_id = self.fuente_id.id
            # Cambia los fields
            if self.cambios_fiels[1][0] != fuente_id or \
                    (self.cambios_fiels[1][0] == fuente_id and not self.organismo_id):
                self.organismo_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('fuente_id', '=', fuente_id),
                             ('obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros de los organimos
                domain_organismo['organismo_id'] = [('id', 'in', partidas.organismo_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[1][0] = fuente_id
        else:
            self.organismo_id = False
            domain_organismo['organismo_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_organismo}

    @api.onchange('organismo_id')
    def cambio_organismo(self):
        domain_region = {}
        if self.organismo_id:
            organismo_id = self.organismo_id.id
            # Cambia los fields
            if self.cambios_fiels[1][1] != organismo_id or \
                    (self.cambios_fiels[1][1] == organismo_id and not self.region_id):
                self.region_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('organismo_id', '=', organismo_id),
                             ('fuente_id', '=', self.fuente_id.id),
                             ('obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros de la region
                domain_region['region_id'] = [('id', 'in', partidas.parroquia_id.canton_id.provincia_id.region_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[1][1] = organismo_id
        else:
            self.region_id = False
            domain_region['region_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_region}

    @api.onchange('region_id')
    def cambio_region(self):
        domain_provincia = {}
        if self.region_id:
            region_id = self.region_id.id
            # Cambia los fields
            if self.cambios_fiels[2][0] != region_id or \
                    (self.cambios_fiels[2][0] == region_id and not self.provincia_id):
                self.provincia_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('parroquia_id.canton_id.provincia_id.region_id', '=', region_id),
                             ('organismo_id', '=', self.organismo_id.id),
                             ('fuente_id', '=', self.fuente_id.id),
                             ('obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros de la fuente
                domain_provincia['provincia_id'] = [('id', 'in', partidas.parroquia_id.canton_id.provincia_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[2][0] = region_id
        else:
            self.provincia_id = False
            domain_provincia['provincia_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_provincia}

    @api.onchange('provincia_id')
    def cambio_provincia(self):
        domain_canton = {}
        if self.provincia_id:
            provincia_id = self.provincia_id.id
            # Cambia los fields
            if self.cambios_fiels[2][1] != provincia_id or \
                    (self.cambios_fiels[2][1] == provincia_id and not self.canton_id):
                self.canton_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('parroquia_id.canton_id.provincia_id', '=', provincia_id),
                             ('organismo_id', '=', self.organismo_id.id),
                             ('fuente_id', '=', self.fuente_id.id),
                             ('obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros de la fuente
                domain_canton['canton_id'] = [('id', 'in', partidas.parroquia_id.canton_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[2][1] = provincia_id
        else:
            self.canton_id = False
            domain_canton['canton_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_canton}

    @api.onchange('canton_id')
    def cambio_canton(self):
        domain_parroquia = {}
        if self.canton_id:
            canton_id = self.canton_id.id
            # Cambia los fields
            if self.cambios_fiels[2][2] != canton_id or \
                    (self.cambios_fiels[2][2] == canton_id and not self.parroquia_id):
                self.parroquia_id = False
                # Obtiene las partidas aprobadas
                partidas = self.env['pre.partida'] \
                    .search([('parroquia_id.canton_id', '=', canton_id),
                             ('organismo_id', '=', self.organismo_id.id),
                             ('fuente_id', '=', self.fuente_id.id),
                             ('obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros de la fuente
                domain_parroquia['parroquia_id'] = [('id', 'in', partidas.parroquia_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[2][2] = canton_id
        else:
            self.parroquia_id = False
            domain_parroquia['parroquia_id'] = [('id', '=', None)]
        # Retorna el domain de la fuente
        return {'domain': domain_parroquia}

    @api.onchange('parroquia_id')
    def cambio_parroquia(self):
        # Agrega los filtros
        domain = {}
        if self.parroquia_id:
            parroquia_id = self.parroquia_id.id
            # Cambia los fields
            if self.cambios_fiels[2][3] != parroquia_id or \
                    (self.cambios_fiels[2][3] == parroquia_id and not self.item_id):
                self.item_id = False
                # Obtiene las partidas aprobadas
                presupuestos = self.env['pre.presupuesto'] \
                    .search([('partida_id.parroquia_id', '=', parroquia_id),
                             ('partida_id.organismo_id', '=', self.organismo_id.id),
                             ('partida_id.fuente_id', '=', self.fuente_id.id),
                             ('partida_id.obra_tarea_id', '=', self.obra_tarea_id.id),
                             ('partida_id.centro_gestor_id', '=', self.centro_gestor_id.id),
                             ('partida_id.tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                             ('partida_id.state', '=', EST_APROBADO)])

                anteriores = self.certificacion_id.certificado_ids.presupuesto_id
                seleccionados = list(set(anteriores.ids).intersection(presupuestos.ids))
                presupuestos_selected = [pre.item_id.id for pre in
                                         list(filter(lambda p: p.id in seleccionados, anteriores)) if pre.item_id]

                # Agrega los filtros del item
                domain_item = []
                domain_item.append(('id', 'in', presupuestos.item_id.ids))
                domain_item.append(('id', 'not in', presupuestos_selected))
                domain_item.append(('transaccional', '=', True))

                if self.certificacion_id.clase_registro_id:
                    cod_reg = self.certificacion_id.clase_registro_id.clase_registro
                    if cod_reg == COD_REG_COM:
                        cod_mov = self.certificacion_id.clase_movimiento_id.clase_modificacion
                        if cod_mov in COD_MOV_GASTO:
                            cod_gas = self.certificacion_id.clase_gasto_id.clase_gasto
                            if cod_gas == COD_GAS_BYE:
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append(('codigo', 'like', COD_GRUPO_84 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_5314 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_5315 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_6314 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_6315 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_7314 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_7315 + ".%"))
                            elif cod_gas == COD_GAS_SUE:
                                domain_item.append("|")
                                domain_item.append("|")
                                domain_item.append(('codigo', 'like', COD_GRUPO_71 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_51 + ".%"))
                                domain_item.append(('codigo', 'like', COD_GRUPO_61 + ".%"))
                            elif cod_gas == COD_GAS_OGA:
                                domain_item.append(('tipo_item_id.codigo', '!=', COD_GRUPO_9))
                    elif cod_reg == COD_REG_DEV:
                        cod_mov = self.certificacion_id.clase_movimiento_id.clase_modificacion
                        if cod_mov == COD_MOV_NOR:
                            cod_gas = self.certificacion_id.clase_gasto_id.clase_gasto
                            if cod_gas == COD_GAS_OGA:
                                domain_item.append(('tipo_item_id.codigo', '=', COD_GRUPO_9))

                if self.proyecto_id.codigo == COD_SIN_PROYECTO:
                    domain_item.append(('tipo_item_id.codigo', 'in', [COD_GRUPO_5, COD_GRUPO_6, COD_GRUPO_9]))
                else:
                    domain_item.append(('tipo_item_id.codigo', 'in', [COD_GRUPO_7, COD_GRUPO_8]))

                domain['item_id'] = domain_item
            # Agrega los datos de estructura
            self.cambios_fiels[2][3] = parroquia_id
        else:
            self.item_id = False
            domain['item_id'] = [('id', '=', None)]
        # Retorna el domain
        return {'domain': domain}

    @api.onchange('item_id')
    def cambio_presupuesto(self):
        if self.certificacion_id and self.item_id:
            # Obtiene el presupuesto del item
            presupuesto_id = self.env['pre.presupuesto'].search([
                ('item_id', '=', self.item_id.id),
                ('partida_id.parroquia_id', '=', self.parroquia_id.id),
                ('partida_id.organismo_id', '=', self.organismo_id.id),
                ('partida_id.fuente_id', '=', self.fuente_id.id),
                ('partida_id.obra_tarea_id', '=', self.obra_tarea_id.id),
                ('partida_id.centro_gestor_id', '=', self.centro_gestor_id.id),
                ('partida_id.tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                ('partida_id.state', '=', EST_APROBADO)
            ])
            if presupuesto_id:
                seleccionados = self.certificacion_id.certificado_ids.presupuesto_id.ids
                if presupuesto_id.id in seleccionados:
                    raise ValidationError("No puede certificar el mismo item presupuestario con la misma estructura")

                if presupuesto_id.saldo_comprometer == 0.0:
                    raise ValidationError("No tiene saldo presupuestario, debe realizar una reforma presupuestria "
                                          "para continuar con la certificacion.")

                self.presupuesto_id = presupuesto_id
            else:
                raise ValidationError("Error item presupuestario no encontrado")
        else:
            self.enlace_id = False
            self.valor_certificado = False
            self.saldo_certificado = False
            self.saldo_comprometer = False

    @api.onchange('presupuesto_id')
    def cambio_presupeusto(self):
        if self.presupuesto_id:
            presupuesto_id = self.presupuesto_id.id
            self.saldo_comprometer = self.presupuesto_id.saldo_comprometer
            # Valida el prepuesto
            seleccionado = self.certificacion_id.certificado_ids.filtered(lambda p: p.presupuesto_id.id == presupuesto_id)
            if len(seleccionado) >= 2:
                raise ValidationError("No puede reformar el mismo item dos veces en el mismo comprobante")

    @api.onchange('valor_certificado')
    def compro_valor_certificado(self):
        if self.presupuesto_id:
            self.saldo_certificado = self.valor_certificado
            if self.valor_certificado == 0.0:
                self.incorrecto = True
                return {
                    'warning': {'title': "Error de valor",
                                'message': "No se puede certificar con un valor de $0.00",
                                'type': 'notification'},
                }
            else:
                self.incorrecto = self.valor_certificado > self.presupuesto_id.saldo_comprometer
            if self.incorrecto:
                return {
                    'warning': {'title': "Error de valor",
                                'message': "El valor certificado supera al saldo por comprometer",
                                'type': 'notification'},
                }

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.presupuesto_id.item_id.codigo) + ' ' + str(record.presupuesto_id.item_id.descripcion)))
        return result

