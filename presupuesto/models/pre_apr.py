# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
import json

from odoo import models, fields, api
from odoo.exceptions import ValidationError

from odoo.addons.presupuesto.utils.constantes import CODS_GRUPO_INGRESO, CODS_GRUPO_EGRESO, COD_GRUPO_1, COD_GRUPO_5, \
    COD_GRUPO_6, COD_GRUPO_9, COD_GRUPO_7, COD_GRUPO_8, COD_GRUPO_2, COD_GRUPO_3, EST_FORMULADO, EST_APROBADO


class DeatellePresupuesto(models.Model):
    _name = "pre.apr.detallepresupuesto"
    _description = "Detalle Presupuesto"

    currency_id = fields.Many2one('res.currency', "Currency")
    item_id = fields.Many2one("ges.cat.cue.tipoitem", required=True)
    grupo = fields.Char("Grupo", store=False, compute='obtener_grupo')
    denomincion = fields.Char(related="item_id.nombre", store=False)
    valor = fields.Monetary("Valor", default=0.0, required=True)
    asignacion = fields.Monetary("Asignacion", default=0.0, required=True)
    porcentaje = fields.Float("Porcentaje", required=True)
    aprobacion_id = fields.Many2one('pre.apr.aprobacionpresupuesto')

    @api.depends('item_id')
    def obtener_grupo(self):
        for record in self:
            record.grupo = "G" + record.item_id.codigo


class BarPlot(models.Model):
    _name = "pre.apr.barplot"
    _description = "Bar Plot"

    titulo = fields.Char("Titulo", required=True)
    bar_graph_data = fields.Text("Bar graph", required=True)
    aprobacion_id = fields.Many2one('pre.apr.aprobacionpresupuesto')


class WarmingLog(models.Model):
    _name = "pre.apr.warminglog"
    _description = "Warming Log"

    tipo = fields.Char("Tipo", default="W", required=True)
    descripcion = fields.Char("Descripcion", required=True)
    aprobacion_id = fields.Many2one('pre.apr.aprobacionpresupuesto')


class AprobacionPresupuesto(models.Model):
    _name = 'pre.apr.aprobacionpresupuesto'
    _description = "Aprobacion Presupuesto"

    currency_id = fields.Many2one('res.currency', "Currency")
    anio = fields.Char(store=False, related='periodo_id.anio')
    periodo_id = fields.Many2one('pre.periodo', string='Periodo', required=True, store=True,
                                 default=lambda self: self.obtener_perido_activo())
    fecha = fields.Date("Fecha", default=fields.Date.today, required=True)
    descripcion = fields.Text("Descripcion", help="Descripcion", required=True)
    suma_egresos = fields.Monetary("Suma egresos", default=0.0, required=True)
    suma_ingresos = fields.Monetary("Suma ingresos", default=0.0, required=True)
    bar_plots = fields.One2many('pre.apr.barplot', "aprobacion_id", required=True)
    logs_validaciones = fields.One2many("pre.apr.warminglog", "aprobacion_id", required=True)
    presupuestos = fields.One2many("pre.apr.detallepresupuesto", "aprobacion_id", required=True)

    # Variables de calculo
    grupos = {}
    lista_validaciones = []

    _sql_constraints = [
        ('pre_apr_per_uk', 'unique (periodo_id)',
         'No puede aprobar el presupuesto dos veces en un mismo periodo'),
    ]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.anio + ' - ' + record.descripcion))
        return result

    @api.model
    def create(self, vals_list):
        # Persiste la aprobacion
        aprobacion = super(AprobacionPresupuesto, self).create(vals_list)
        # actualiza los estados de los presupuesto
        presupuestos = self.env['pre.partida'].search([
            ['state', '=', EST_FORMULADO]
            # Falta filtro periodo
        ])
        presupuestos.update({'state': EST_APROBADO})
        # Retorna la certificacion
        return aprobacion

    @api.constrains('presupuestos')
    def validar_presupuestos(self):
        for record in self:
            if record.suma_ingresos <= 0.0 and record.suma_egresos <= 0.0:
                raise ValidationError("El total de ingresos y egresos bebe ser mayor a $0.00")
            elif record.suma_ingresos != record.suma_egresos:
                raise ValidationError("El total de ingresos debe ser igual al total de egresos")
            else:
                presupeusto_g7 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_7, record.presupuestos))
                if presupeusto_g7.porcentaje >= 70:
                    presupeusto_g5 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_5, record.presupuestos))
                    presupeusto_g6 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_6, record.presupuestos))
                    presupeusto_g9 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_9, record.presupuestos))
                    porcentage_g5_g6_g9 = presupeusto_g5.porcentaje + presupeusto_g6.porcentaje + presupeusto_g9.porcentaje
                    if porcentage_g5_g6_g9 > 30:
                        raise ValidationError("Su presupuesto supera el 30% de gasto corriente")
                else:
                    raise ValidationError("Su presupuesto es menor al 70% de gasto de inversion")

    def obtener_perido_activo(self):
        periodo = self.env['pre.periodo'].search([('activo', '=', True)])
        if periodo and len(periodo) == 1:
            return periodo

    @api.onchange('presupuestos')
    def cambio_presupuesto(self):
        if not self.presupuestos:
            # valida los presupuesto
            self.validar_presupuesto()

    def validar_presupuesto(self):
        # Inicializar las variables
        self.lista_validaciones = []
        self.descripcion = "APROBACION PRESUPUESTARIA - PERIODO ( " + self.anio + " )"
        self.bar_plots = False
        self.presupuestos = False
        self.logs_validaciones = False
        self.sumar_ingresos_egresos()
        # Valida si los totales son iguales
        if self.suma_ingresos <= 0.0 and self.suma_egresos <= 0.0:
            self.llenar_lista_graficas()
            self.agregar_log_validacion("El total de ingresos y egresos bebe ser mayor a $0.00", "D")
        elif self.suma_ingresos != self.suma_egresos:
            # Muestra las graficas de los presupeusto
            self.llenar_lista_graficas()
            self.agregar_log_validacion("El total de ingresos debe ser igual al total de egresos", "D")
        else:
            if self.validar_grupo_1():
                # Muestra las graficas de los presupeusto
                self.llenar_lista_graficas(self.suma_ingresos, self.suma_egresos)
                presupeusto_g7 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_7, self.presupuestos))
                if presupeusto_g7.porcentaje >= 70:
                    presupeusto_g5 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_5, self.presupuestos))
                    presupeusto_g6 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_6, self.presupuestos))
                    presupeusto_g9 = next(filter(lambda p: p.item_id.codigo == COD_GRUPO_9, self.presupuestos))
                    porcentage_g5_g6_g9 = presupeusto_g5.porcentaje + presupeusto_g6.porcentaje + presupeusto_g9.porcentaje
                    if porcentage_g5_g6_g9 <= 30:
                        self.agregar_log_validacion("El presupuesto es correcto", "S")
                    else:
                        self.agregar_log_validacion("Su presupuesto supera el 30% de gasto corriente", "D")
                else:
                    self.agregar_log_validacion("Su presupuesto es menor al 70% de gasto de inversion", "D")
            else:
                # Muestra las graficas de los presupeusto
                self.llenar_lista_graficas(self.suma_ingresos, self.suma_egresos)
                self.agregar_log_validacion("El presupuesto es incorrecto", "D")
        # Agrega los mensaje de validacion
        self.logs_validaciones = self.lista_validaciones

    def sumar_ingresos_egresos(self):
        """
            Valida los ingreso y egresos
        :return:
        """
        self.inicializar_valores_grupo()
        # Query que suma los presupuesto de todos los grupos.
        self.env.cr.execute("""select t.codigo as codigo, sum(p.valor) as suma 
                               from pre_presupuesto p
                                    join pre_partida p1 on p1.id = p.partida_id and p1.state = %s
                                    join pre_periodocentrogestor pr on pr.id = p1.centro_gestor_id 
                                    join pre_periodo per on per.id = pr.periodo_id and per.id = %s
                                    join ges_cat_cue_item i on i.id = p.item_id
                                    join ges_cat_cue_tipoitem t on t.id = i.tipo_item_id
                               group by t.codigo""", (EST_FORMULADO, self.periodo_id.id))
        suma_grupos = self.env.cr.dictfetchall()
        # Valida si hay items presupuestarios
        if len(suma_grupos):
            # Suma los grupos de ingreso y egreso.
            self.suma_ingresos, self.suma_egresos = 0.0, 0.0
            for grupo in suma_grupos:
                if grupo['codigo'] in CODS_GRUPO_INGRESO:
                    self.suma_ingresos += grupo['suma']
                    self.grupos[grupo['codigo']] = grupo['suma']
                elif grupo['codigo'] in CODS_GRUPO_EGRESO:
                    self.suma_egresos += grupo['suma']
                    self.grupos[grupo['codigo']] = grupo['suma']
            self.suma_ingresos, self.suma_egresos = round(self.suma_ingresos, 2), round(self.suma_egresos, 2)
        else:
            self.agregar_log_validacion("No hay partidas presupuestarias registradas para este periodo")
        # Llena la lista de presupuesto
        self.llenar_lista_grupos()

    def llenar_lista_grupos(self):
        """
        Llena la lista de grupos
        :return:
        """
        # Llena la lista con la descripcion de los presupuesto
        lista_presupuestos = []
        self.env.cr.execute("select id, codigo from ges_cat_cue_tipoitem")
        descripcion_grupos = self.env.cr.dictfetchall()
        for grupo in descripcion_grupos:
            if grupo['codigo'] in CODS_GRUPO_INGRESO:
                lista_presupuestos.append((0, 0, {
                    'item_id': grupo['id'],
                    'valor': self.grupos[grupo['codigo']],
                }))
            elif grupo['codigo'] in CODS_GRUPO_EGRESO:
                lista_presupuestos.append((0, 0, {
                    'item_id': grupo['id'],
                    'valor': self.grupos[grupo['codigo']],
                }))
        # Actualiza la lista de presupuestos
        self.presupuestos = lista_presupuestos

    def llenar_lista_graficas(self, suma_ingresos=0.0, suma_egresos=0.0):
        """
        Agrega las graficas de los presupuestos
        :param suma_ingresos:
        :param suma_egresos:
        :return:
        """
        # Dibujar los graficos de los presupuesto
        self.bar_plots = [
            (0, 0, {
                'titulo': "Presupuesto de ingreso",
                'bar_graph_data': json.dumps(self.get_graph_grupos(
                    CODS_GRUPO_INGRESO, suma_ingresos)
                )
            }),
            (0, 0, {
                'titulo': "Presupuesto de egreso",
                'bar_graph_data': json.dumps(self.get_graph_grupos(
                    CODS_GRUPO_EGRESO, suma_egresos)
                )
            })
        ]

    def get_graph_grupos(self, grupos, suma_total):
        """
        Genera los valores de la graficas
        :param grupos:
        :param suma_total:
        :return:
        """
        values = []
        for presupuesto in self.presupuestos:
            grupo_codigo = presupuesto.item_id.codigo
            if presupuesto.item_id.codigo in grupos:
                if suma_total:
                    asignacion = self.grupos[grupo_codigo]
                    porcentaje = round(presupuesto.valor * 100 / suma_total, 2)
                else:
                    asignacion = 0.0
                    porcentaje = 0.0
                values.append({"label": presupuesto.grupo, "value": porcentaje})
                presupuesto.asignacion = asignacion
                presupuesto.porcentaje = porcentaje
        return [{'values': values, 'color': '#7c7bad'}]

    def agregar_log_validacion(self, mensaje, tipo="W"):
        """
        Agregar los mensajes de validacion
        :param mensaje:
        :param tipo:
        :return:
        """
        self.lista_validaciones.append((0, 0, {'tipo': tipo, 'descripcion': mensaje}))

    def inicializar_valores_grupo(self):
        """
        Inicializa los grupos con valores de creo
        :return:
        """
        self.grupos = {
            # Grupos de ingreso
            COD_GRUPO_1: 0.0,
            COD_GRUPO_2: 0.0,
            COD_GRUPO_3: 0.0,

            # Grupos de egreso
            COD_GRUPO_5: 0.0,
            COD_GRUPO_6: 0.0,
            COD_GRUPO_7: 0.0,
            COD_GRUPO_8: 0.0,
            COD_GRUPO_9: 0.0
        }

    def validar_grupo_1(self):
        """
        Validacion del grupo G1
        :return:
        """
        if self.verificar_suma_grupo(COD_GRUPO_1, COD_GRUPO_5):
            self.restar_suma_grupo(COD_GRUPO_1, COD_GRUPO_5)
            if self.verificar_suma_grupo(COD_GRUPO_1, COD_GRUPO_6):
                self.restar_suma_grupo(COD_GRUPO_1, COD_GRUPO_6)
                if self.verificar_suma_grupo(COD_GRUPO_1, COD_GRUPO_9):
                    self.restar_suma_grupo(COD_GRUPO_1, COD_GRUPO_9)
                    if self.verificar_suma_grupo(COD_GRUPO_1, COD_GRUPO_7):
                        self.restar_suma_grupo(COD_GRUPO_1, COD_GRUPO_7)
                        if self.verificar_suma_grupo(COD_GRUPO_1, COD_GRUPO_8):
                            # Aprobacion del presupuesto
                            return True
                        else:
                            # Agrega alterta de validacion
                            self.agregar_log_validacion("Gastos de capital (G8) excede ingreso corriente (G1)")
                            return self.validar_grupo_2_4()
                    else:
                        return self.validar_grupo_2_3()
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Aplicacion de financiamiento (G9) excede ingreso corriente (G1)")
                    return self.validar_grupo_2_2()
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de produccion (G6) excede ingreso corriente (G1)")
                return self.validar_grupo_2_1()
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos corriente (G5) excede ingreso corriente (G1)")
            return self.validar_grupo_2()

    def validar_grupo_2(self):
        """
        Validacion del grupo G2
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_5, COD_GRUPO_1)
        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_5):
            self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_5)
            if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_6):
                self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_6)
                if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7):
                    self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7)
                    if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8):
                        self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8)
                        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_9):
                            # Aprovacion presupuesto
                            return True
                        else:
                            # Agrega alterta de validacion
                            self.agregar_log_validacion("Aplicacion de financiamiento (G9) excede ingreso de capital (G2)")
                            return self.validar_grupo_3_4(COD_GRUPO_9)
                    else:
                        # Agrega alterta de validacion
                        self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de capital (G2)")
                        return self.validar_grupo_3_3(COD_GRUPO_8, COD_GRUPO_9, "Gastos de capital (G8)")
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de capital (G2)")
                    return self.validar_grupo_3_2()
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de produccion (G6) excede ingreso de capital (G2)")
                return self.validar_grupo_3_1()
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos corriente (G5) excede ingreso de capital (G2)")
            return self.validar_grupo_3()

    def validar_grupo_2_1(self):
        """
        Validacion del grupo G2
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_6, COD_GRUPO_1)
        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_6):
            self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_6)
            if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7):
                self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7)
                if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8):
                    self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8)
                    if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_9):
                        # Aprovacion presupuesto
                        return True
                    else:
                        # Agrega alterta de validacion
                        self.agregar_log_validacion("Aplicacion de financiamiento (G9) excede ingreso de capital (G2)")
                        return self.validar_grupo_3_4(COD_GRUPO_9)
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de capital (G2)")
                    return self.validar_grupo_3_3(COD_GRUPO_8, COD_GRUPO_9, "Gastos de capital (G8)")
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de capital (G2)")
                return self.validar_grupo_3_2()
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos de produccion (G6) excede ingreso de capital (G2)")
            return self.validar_grupo_3_1()

    def validar_grupo_2_2(self):
        """
        Validacion del grupo G2
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_9, COD_GRUPO_1)
        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_9):
            self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7)
            if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7):
                self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7)
                if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8):
                    # Aprovacion presupuesto
                    return True
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de capital (G2)")
                    return self.validar_grupo_3_4(COD_GRUPO_8, COD_GRUPO_9)
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de capital (G2)")
                return self.validar_grupo_3_3(COD_GRUPO_7, COD_GRUPO_8, "Gastos de inversion (G7)")
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Aplicacion de financiamiento (G9) excede ingreso de capital (G2)")
            return self.validar_grupo_3_5()

    def validar_grupo_2_3(self):
        """
        Validacion del grupo G2
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_7, COD_GRUPO_1)
        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7):
            self.restar_suma_grupo(COD_GRUPO_2, COD_GRUPO_7)
            if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8):
                # Aprovacion presupuesto
                return True
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de capital (G2)")
                return self.validar_grupo_3_4(COD_GRUPO_8)
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de capital (G2)")
            return self.validar_grupo_3_3(COD_GRUPO_7, COD_GRUPO_8, "Gastos de inversion (G7)")

    def validar_grupo_2_4(self):
        """
        Validacion del grupo G2
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_8, COD_GRUPO_1)
        if self.verificar_suma_grupo(COD_GRUPO_2, COD_GRUPO_8):
            # Aprovacion presupuesto
            return True
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de capital (G2)")
            return self.validar_grupo_3_4(COD_GRUPO_8)

    def validar_grupo_3(self):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_5, COD_GRUPO_2)
        if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_5):
            self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_5)
            if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7):
                self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7)
                if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8):
                    self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8)
                    if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_9, 0):
                        # Aprovacion presupuesto
                        return True
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de financiamiento (G3)")
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de financiamiento (G3)")
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos corrientes (G5) excede ingreso de financiamiento (G3)")
        return False

    def validar_grupo_3_1(self):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_6, COD_GRUPO_2)
        if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_6):
            self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_6)
            if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7):
                self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7)
                if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8):
                    self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8)
                    if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_9, 0):
                        # Aprovacion presupuesto
                        return True
                else:
                    # Agrega alterta de validacion
                    self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de financiamiento (G3)")
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de financiamiento (G3)")
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos de producccion (G6) excede ingreso de financiamiento (G3)")
        return False

    def validar_grupo_3_2(self):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_7, COD_GRUPO_2)
        if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7):
            self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7)
            if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8):
                self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8)
                if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_9, 0):
                    # Aprovacion presupuesto
                    return True
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de capital (G8) excede ingreso de financiamiento (G3)")
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de financiamiento (G3)")
        return False

    def validar_grupo_3_3(self, codigo_grupo1, codigo_grupo2, mensaje):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(codigo_grupo1, COD_GRUPO_2)
        if self.verificar_suma_grupo(COD_GRUPO_3, codigo_grupo1):
            self.restar_suma_grupo(COD_GRUPO_3, codigo_grupo1)
            if self.verificar_suma_grupo(COD_GRUPO_3, codigo_grupo2, 0):
                # Aprovacion presupuesto
                return True
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("{0} excede ingreso de financiamiento (G3)".format(mensaje))
        return False

    def validar_grupo_3_4(self, codigo_grupo1, codigo_grupo2=None):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(codigo_grupo1, COD_GRUPO_2)
        if self.verificar_suma_grupo(codigo_grupo2 if codigo_grupo2 else COD_GRUPO_3,
                                     codigo_grupo1, 0):
            # Aprovacion presupuesto
            return True
        return False

    def validar_grupo_3_5(self):
        """
        Validacion del grupo G3
        :return:
        """
        self.restar_suma_grupo(COD_GRUPO_9, COD_GRUPO_2)
        if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_9):
            if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7):
                self.restar_suma_grupo(COD_GRUPO_3, COD_GRUPO_7)
                if self.verificar_suma_grupo(COD_GRUPO_3, COD_GRUPO_8, 0):
                    # Aprovacion presupuesto
                    return True
            else:
                # Agrega alterta de validacion
                self.agregar_log_validacion("Gastos de inversion (G7) excede ingreso de financiamiento (G3)")
        else:
            # Agrega alterta de validacion
            self.agregar_log_validacion("Aplicacion al capital (G9) excede ingreso de financiamiento (G3)")
        return False

    def verificar_suma_grupo(self, codigo_i, codigo_e, tipo=None):
        """
        Verifica la suma entre dos grupos
        :param codigo_i:
        :param codigo_e:
        :param tipo:
        :return:
        """
        if tipo == 0:
            return self.grupos[codigo_i] == self.grupos[codigo_e]
        else:
            return self.grupos[codigo_i] >= self.grupos[codigo_e]

    def restar_suma_grupo(self, codigo_i, codigo_e):
        """
        Resta la suma de valores entre dos grupos
        :param codigo_i:
        :param codigo_e:
        :return:
        """
        self.grupos[codigo_i] -= self.grupos[codigo_e]
        self.grupos[codigo_i] = round(self.grupos[codigo_i], 2)
        self.grupos[codigo_e] = 0
