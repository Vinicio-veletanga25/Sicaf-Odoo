# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
import json

from odoo import api, fields, models, _
from odoo.addons.presupuesto.utils.constantes import COD_CLA_REF, COD_CLA_TRI, COD_TIP_EGR, EST_APROBADO, \
    COD_GRUPO_5, COD_GRUPO_6, COD_GRUPO_9, COD_GRUPO_8, COD_GRUPO_7, COD_GRUPO_51, COD_GRUPO_61, \
    COD_GRUPO_71, COD_CLA_TRE, COD_TIP_ING, COD_CLA_SCA, COD_CLA_SCN, COD_CLA_RC, CODS_GRUPO_EGRESO, COD_GRUPO_75
from odoo.exceptions import ValidationError
from num2words import num2words

from odoo.addons.presupuesto.utils.model_utils import compute_default_codigo


class Reformar(models.Model):
    _name = 'pre.reformar'
    _description = 'Presupuesto - Reformar'
    _rec_name = 'descripcion'

    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', required=True, default=lambda self: compute_default_codigo(self, 3), readonly=True,
                         help='Código de la reforma')
    numero = fields.Char('Numero', readonly=True, store=False, compute='obtener_numero')
    fecha = fields.Date('Fecha', required=True, default=fields.Date.today, help='Fecha')
    descripcion = fields.Text('Descripción', required=True, help='Descripción')
    estado = fields.Boolean('Estado', default=False, help='Estado')

    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro gestor', required=True,
                                       help='Periodo del centro gestor',
                                       domain="[('periodo_id.activo', '=', True)]")
    medio_reforma_id = fields.Many2one("pre.cat.medioreforma", required=True, store=False, readonly=False,
                                       default=lambda self: self.clase_reforma_id.medio_reforma_id)
    clase_reforma_id = fields.Many2one("pre.cat.subclasereforma", required=True)

    # Atributos para transferencia interna
    programa_institucional_id = fields.Many2one('pre.pro.programainstitucional', store=False, readonly=False,
                                                default=lambda self: self.producto_institucional_id.
                                                programa_institucional_id)
    producto_institucional_id = fields.Many2one("pre.pro.productoinstitucional", store=False, readonly=False,
                                                default=lambda self: self.actividad_id.producto_institucional_id)
    proyecto_id = fields.Many2one("pre.pro.proyecto", store=False, readonly=False,
                                  default=lambda self: self.actividad_id.proyecto_id)
    actividad_id = fields.Many2one("pre.pro.actividad")

    documento_informante = fields.Char("Documento informante")
    fecha_documento = fields.Date('Fecha documento')

    # Atributos para transferencia externa y demas reformas
    informe = fields.Char("Informe")
    fecha_informe = fields.Date('Fecha informe', help='Fecha informe')
    acta = fields.Char("Acta")
    fecha_acta = fields.Date('Fecha acta', help='Fecha acta')
    resolucion = fields.Char("Resolucion")
    fecha_resolucion = fields.Date('Fecha resolucion', help='Fecha resolucion')

    valor_total = fields.Monetary('Valor', required=True, default=0.0, help='Valor')
    reforma_ids = fields.One2many('pre.reforma', 'reformar_id', string='Items Reformados', help='Items Reformados')
    reforma_egreso_ids = fields.One2many('pre.reforma', 'reformar_id', store=False, string='Items Reformados',
                                         readonly=False,
                                         default=lambda self:
                                         self.reforma_ids.filtered(lambda r: r.cod_tipo_presupuesto == COD_TIP_EGR))
    reforma_ingreso_ids = fields.One2many('pre.reforma', 'reformar_id', store=False, string='Items Reformados',
                                          readonly=False,
                                          default=lambda self:
                                          self.reforma_ids.filtered(lambda r: r.cod_tipo_presupuesto == COD_TIP_ING))

    state = fields.Selection([('registrado', 'REGISTRADO'), ('solicitado', 'SOLICITADO'), ('aprobado', 'APROBADO')])

    def obtener_es_editar(self):
        return self.cambio_field_train(True) or self.cambio_field_traex(True)

    # Atributos de vista
    is_tipo_egr = fields.Boolean(store=False, default=True)
    cod_tipo_ing = fields.Char(store=False, default=COD_TIP_ING)
    cod_tipo_egr = fields.Char(store=False, default=COD_TIP_EGR)
    is_editar = fields.Boolean(store=False, default=obtener_es_editar)
    valor_total_texto = fields.Char(store=False, readonly=True, compute="total_en_texto")

    is_tra_int = fields.Boolean(store=False, default=lambda self: self.clase_reforma_id.codigo == COD_CLA_TRI)
    is_tra_ext = fields.Boolean(store=False, default=lambda self: self.clase_reforma_id.codigo == COD_CLA_TRE)
    is_tra_sca = fields.Boolean(store=False, default=lambda self: self.clase_reforma_id.codigo == COD_CLA_SCA)
    is_tra_scn = fields.Boolean(store=False, default=lambda self: self.clase_reforma_id.codigo == COD_CLA_SCN)
    is_tra_rc = fields.Boolean(store=False, default=lambda self: self.clase_reforma_id.codigo == COD_CLA_RC)

    # Atributos de calculo
    cambios_fiels = [None,
                     [None, None],
                     [None, None, None, None]]

    @api.depends('fecha', 'codigo')
    def obtener_numero(self):
        for record in self:
            record.numero = str(record.fecha.year) + ' - ' + record.codigo

    def cambiar_solicitado(self):
        self.state = "solicitado"

    def cambiar_aprobado(self):
        self.state = "aprobado"
        # Actualiza el valor codificado y saldo x comprometer
        for reforma in self.reforma_ids:
            valor_modificado = reforma.presupuesto_id.valor_modificado
            if reforma.es_incremento:
                valor_modificado += reforma.valor_reforma
            else:
                valor_modificado -= reforma.valor_reforma
            valor_codificado = reforma.presupuesto_id.valor + valor_modificado
            saldo_comprometer = valor_codificado - reforma.presupuesto_id.valor_certificado - \
                                reforma.presupuesto_id.valor_comprometido
            reforma.presupuesto_id.update({
                'valor_modificado': valor_modificado,
                'valor_codificado': valor_codificado,
                'saldo_comprometer': saldo_comprometer
            })

    @api.depends('valor_total')
    def total_en_texto(self):
        for record in self:
            if record.valor_total:
                record.valor_total_texto = num2words(record.valor_total, lang='es')\
                    .title().upper()
            else:
                record.valor_total_texto = False

    @api.onchange('centro_gestor_id')
    def cambio_centro_gestor(self):
        domain_medio = {}
        if self.centro_gestor_id:
            id_centro_gestor = self.centro_gestor_id.id
            # Cambia los fields
            if self.cambios_fiels[0] != id_centro_gestor or \
                    (self.cambios_fiels[0] == id_centro_gestor and not self.medio_reforma_id):
                self.medio_reforma_id = False
                domain_medio['medio_reforma_id'] = [('clase_reforma_id.codigo', '=', COD_CLA_REF)]
            self.cambios_fiels[0] = id_centro_gestor
        else:
            self.medio_reforma_id = False
            domain_medio['medio_reforma_id'] = [('id', '=', None)]
        return {'domain': domain_medio}

    @api.onchange('medio_reforma_id')
    def cambio_medio_reforma(self):
        if self.medio_reforma_id:
            medio_id = self.medio_reforma_id.id
            # Cambia los fields
            if self.cambios_fiels[1][0] != medio_id or \
                    (self.cambios_fiels[1][0] == medio_id and not self.clase_reforma_id):
                self.clase_reforma_id = False
            self.cambios_fiels[1][0] = medio_id
        else:
            self.clase_reforma_id = False

    @api.onchange('clase_reforma_id')
    def cambio_clase_reforma(self):
        if self.clase_reforma_id:
            if self.clase_reforma_id.codigo == COD_CLA_TRI:
                # Inicializa los campos de transferencia inerna
                domain_programa = {}
                self.limpiar_valores_vista()
                self.is_tra_int = True
                calse_id = self.clase_reforma_id.id
                # Cambia los fields
                if self.cambios_fiels[1][1] != calse_id or \
                        (self.cambios_fiels[1][1] == calse_id and not self.programa_institucional_id):
                    self.programa_institucional_id = False
                    # Obtiene las partidas aprobadas
                    centro_gestor_id = self.centro_gestor_id.id
                    partidas = self.env['pre.partida'] \
                        .search([('centro_gestor_id', '=', centro_gestor_id),
                                 ('tipo_id.codigo', '=', COD_TIP_EGR),
                                 ('state', '=', EST_APROBADO)])
                    # Agrega los filtros del producto
                    domain_programa['programa_institucional_id'] = \
                        [('id', 'in', partidas.obra_tarea_id.actividad_id.producto_institucional_id
                          .programa_institucional_id.ids)]
                self.cambios_fiels[1][1] = calse_id
                self.descripcion = "REFORMA PRESUPUESTARIA (TRASPASO DENTRO DE UN PROGRAMA).- "
                # Retorna el domain del producto
                return {'domain': domain_programa}
            elif self.clase_reforma_id.codigo == COD_CLA_TRE:
                # Inicializa los campos de transferencia externa
                self.limpiar_valores_vista()
                self.is_tra_ext = True
                self.descripcion = "REFORMA PRESUPUESTARIA (TRASPASO ENTRE PROGRAMAS).- "
            elif self.clase_reforma_id.codigo == COD_CLA_SCA:
                # Inicializa los campos de transferencia externa
                self.limpiar_valores_vista()
                self.is_tra_sca = True
                self.descripcion = "REFORMA PRESUPUESTARIA (SUPLEMENTO DE CRÉDITOS ADICIONALES PARA SERVICIOS " \
                                   "CONSIDERADOS EN EL PRESUPUESTO).- "
            elif self.clase_reforma_id.codigo == COD_CLA_SCN:
                # Inicializa los campos de transferencia externa
                self.limpiar_valores_vista()
                self.is_tra_scn = True
                self.descripcion = "REFORMA PRESUPUESTARIA (SUPLEMENTO DE CRÉDITOS PARA NUEVOS SERVICIOS NO " \
                                   "CONSIDERADOS EN EL PRESUPUESTO).- "
            elif self.clase_reforma_id.codigo == COD_CLA_RC:
                # Inicializa los campos de transferencia externa
                self.limpiar_valores_vista()
                self.is_tra_rc = True
                self.descripcion = "REFORMA PRESUPUESTARIA (SUPLEMENTO DE CRÉDITOS NUEVO).- "
        else:
            self.limpiar_valores_vista()

    def limpiar_valores_vista(self):
        """
            Limpia los valores setiados de los campos
        """
        # Limpia los tipos de transferencia
        self.is_tra_int = False
        self.is_tra_ext = False
        self.is_tra_sca = False
        self.is_tra_scn = False
        self.is_tra_rc = False
        self.descripcion = ""
        # campos transferencia interna
        self.programa_institucional_id = False
        self.documento_informante = False
        self.fecha_documento = False
        # campos transferencia externa
        self.informe = False
        self.fecha_informe = False
        self.acta = False
        self.fecha_acta = False
        self.resolucion = False
        self.fecha_resolucion = False
        # Limpia las listas
        self.reforma_ids = False

    @api.onchange('programa_institucional_id')
    def cambio_programa_institucional(self):
        domain_producto = {}
        if self.programa_institucional_id:
            programa_id = self.programa_institucional_id.id
            # Cambia los fields
            if self.cambios_fiels[2][0] != programa_id or \
                    (self.cambios_fiels[2][0] == programa_id and not self.producto_institucional_id):
                self.producto_institucional_id = False
                # Obtiene las partidas aprobadas
                centro_gestor_id = self.centro_gestor_id.id
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id.producto_institucional_id.programa_institucional_id', '=',
                              programa_id),
                             ('centro_gestor_id', '=', centro_gestor_id),
                             ('tipo_id.codigo', '=', COD_TIP_EGR),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros del producto
                domain_producto['producto_institucional_id'] = \
                    [('id', 'in', partidas.obra_tarea_id.actividad_id.producto_institucional_id.ids)]
            self.cambios_fiels[2][0] = programa_id
        else:
            self.producto_institucional_id = False
            domain_producto['producto_institucional_id'] = [('id', 'in', None)]
        # Retorna el domain del producto
        return {'domain': domain_producto}

    @api.onchange('producto_institucional_id')
    def cambio_producto_institucional(self):
        domain_proyecto = {}
        if self.producto_institucional_id:
            producto_id = self.producto_institucional_id.id
            # Cambia los fields
            if self.cambios_fiels[2][1] != producto_id or \
                    (self.cambios_fiels[2][1] == producto_id and not self.proyecto_id):
                self.proyecto_id = False
                # Obtiene las partidas aprobadas
                centro_gestor_id = self.centro_gestor_id.id
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id.producto_institucional_id', '=', producto_id),
                             ('centro_gestor_id', '=', centro_gestor_id),
                             ('tipo_id.codigo', '=', COD_TIP_EGR),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros del producto
                domain_proyecto['proyecto_id'] = [('id', 'in', partidas.obra_tarea_id.actividad_id.proyecto_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[2][1] = producto_id
        else:
            self.proyecto_id = False
            domain_proyecto['proyecto_id'] = [('id', 'in', None)]
        # Retorna el domain del producto
        return {'domain': domain_proyecto}

    @api.onchange('proyecto_id')
    def cambio_proyecto_institucional(self):
        domain_actividad = {}
        if self.proyecto_id:
            proyecto_id = self.proyecto_id.id
            # Cambia los fields
            if self.cambios_fiels[2][2] != proyecto_id or \
                    (self.cambios_fiels[2][2] == proyecto_id and not self.actividad_id):
                self.actividad_id = False
                # Obtiene las partidas aprobadas
                centro_gestor_id = self.centro_gestor_id.id
                partidas = self.env['pre.partida'] \
                    .search([('obra_tarea_id.actividad_id.proyecto_id', '=', proyecto_id),
                             ('obra_tarea_id.actividad_id.producto_institucional_id', '=',
                              self.producto_institucional_id.id),
                             ('centro_gestor_id', '=', centro_gestor_id),
                             ('tipo_id.codigo', '=', COD_TIP_EGR),
                             ('state', '=', EST_APROBADO)])
                # Agrega los filtros del producto
                domain_actividad['actividad_id'] = [('id', 'in', partidas.obra_tarea_id.actividad_id.ids)]
            # Agrega los datos de estructura
            self.cambios_fiels[2][2] = proyecto_id
        else:
            self.actividad_id = False
            domain_actividad['actividad_id'] = [('id', 'in', None)]
        # Retorna el domain del producto
        return {'domain': domain_actividad}

    @api.onchange('actividad_id')
    def cambio_actividad(self):
        if self.actividad_id:
            actividad_id = self.actividad_id.id
            # Cambia los fields
            if self.cambios_fiels[2][3] != actividad_id:
                self.reforma_ids = False
            self.cambios_fiels[2][3] = actividad_id
        else:
            self.reforma_ids = False

    @api.onchange('fecha_documento')
    def cambio_fechaa_documento(self):
        if self.fecha_documento:
            if self.fecha_documento > self.fecha:
                self.fecha_documento = False
                raise ValidationError("La fecha del documento debe ser menor o igual a la fecha actual")
            # Verific si es editar
            self.cambio_field_train()

    @api.onchange('fecha_informe')
    def cambio_fecha_informe(self):
        if self.fecha_informe:
            if self.fecha_informe > self.fecha:
                self.fecha_informe = False
                raise ValidationError("La fecha del informe debe ser menor o igual a la fecha actual")
            # Verific si es editar
            self.cambio_field_traex()

    @api.onchange('fecha_acta')
    def cambio_fecha_acta(self):
        if self.fecha_acta:
            if self.fecha_informe:
                if self.fecha_acta > self.fecha_informe:
                    self.fecha_acta = False
                    raise ValidationError("La fecha del acta debe ser menor o igual a la fecha del informe")
            else:
                raise ValidationError("Debe seleccionar la fecha de informe antes que la de acta")
            # Verific si es editar
            self.cambio_field_traex()

    @api.onchange('fecha_resolucion')
    def cambio_fecha_resolucion(self):
        if self.fecha_resolucion:
            if self.fecha_acta:
                if self.fecha_resolucion > self.fecha_acta:
                    self.fecha_resolucion = False
                    raise ValidationError("La fecha de resolucion debe ser menor o igual a la fecha del acta")
            else:
                raise ValidationError("Debe seleccionar la fecha de acta antes que la de resolucion")
            # Verific si es editar
            self.cambio_field_traex()

    @api.onchange('actividad_id', 'documento_informante')
    def cambio_field_train(self, main=False):
        es_editar = self.actividad_id and self.documento_informante and self.fecha_documento
        if main:
            return es_editar
        else:
            self.is_editar = es_editar

    @api.onchange('informe', 'acta', 'resolucion')
    def cambio_field_traex(self, main=False):
        es_editar = self.informe and self.fecha_informe and self.acta and self.fecha_acta \
                             and self.resolucion and self.fecha_resolucion
        if main:
            return es_editar
        else:
            self.is_editar = es_editar

    @api.onchange('reforma_ids')
    def cambio_reformas(self):
        # Verifica el tipo de transacion
        self.valor_total = 0.0
        if self.is_tra_int or self.is_tra_ext:
            suma_incremento, suma_disminucion = 0.0, 0.0
            for reforma in self.reforma_ids:
                if not reforma.incorrecto and reforma.valor_reforma <= 0:
                    reforma.incorrecto = True
                if reforma.es_incremento:
                    suma_incremento += reforma.valor_reforma
                else:
                    suma_disminucion += reforma.valor_reforma
            if suma_incremento != 0 and suma_incremento == suma_disminucion:
                self.valor_total = suma_incremento
                self.total_en_texto()
        elif self.is_tra_scn or self.is_tra_sca:
            suma_incremento_i, suma_incremento_e = 0.0, 0.0
            for reforma in self.reforma_ids:
                if not reforma.incorrecto and reforma.valor_reforma <= 0:
                    reforma.incorrecto = True
                if reforma.is_tipo_egr:
                    suma_incremento_e += reforma.valor_reforma
                else:
                    suma_incremento_i += reforma.valor_reforma
            if suma_incremento_i != 0 and suma_incremento_i == suma_incremento_e:
                self.valor_total = suma_incremento_i
                self.total_en_texto()
        elif self.is_tra_rc:
            suma_disminucion_i, suma_disminucion_e = 0.0, 0.0
            for reforma in self.reforma_ids:
                if not reforma.incorrecto and reforma.valor_reforma <= 0:
                    reforma.incorrecto = True
                if reforma.is_tipo_egr:
                    suma_disminucion_e += reforma.valor_reforma
                else:
                    suma_disminucion_i += reforma.valor_reforma
            if suma_disminucion_e != 0 and suma_disminucion_e == suma_disminucion_i:
                self.valor_total = suma_disminucion_e
                self.total_en_texto()

        # Filtra los items de presupeusto
        self.reforma_egreso_ids = self.reforma_ids.filtered(lambda ref: ref.cod_tipo_presupuesto == COD_TIP_EGR)
        self.reforma_ingreso_ids = self.reforma_ids.filtered(lambda ref: ref.cod_tipo_presupuesto == COD_TIP_ING)

    @api.onchange('reforma_egreso_ids')
    def cambio_reformas_egreso(self):
        """
            Verifica los cambios de la lista de egresos y actualiza la tabla principal
        """
        egresos = self.reforma_ids.filtered(lambda ref: ref.cod_tipo_presupuesto == COD_TIP_EGR)
        if len(self.reforma_egreso_ids) < len(egresos):
            eliminados = list(set(egresos.presupuesto_id.ids)
                              .difference(self.reforma_egreso_ids.presupuesto_id.ids))
            self.reforma_ids = self.reforma_ids.filtered(lambda ref: ref.presupuesto_id.id not in eliminados)
        else:
            self.reforma_ids = self.reforma_ids.union(self.reforma_egreso_ids)
        # Verifica si algun registor esta incorrecto
        for reforma in self.reforma_egreso_ids:
            if not reforma.incorrecto and reforma.valor_reforma <= 0.0:
                reforma.incorrecto = True

    @api.onchange('reforma_ingreso_ids')
    def cambio_reformas_ingreso(self):
        """
            Verifica los cambios de la lista de ingreso y actualiza la tabal principal
        """
        ingresos = self.reforma_ids.filtered(lambda ref: ref.cod_tipo_presupuesto == COD_TIP_ING)
        if len(self.reforma_ingreso_ids) < len(ingresos):
            eliminados = list(set(ingresos.presupuesto_id.ids)
                              .difference(self.reforma_ingreso_ids.presupuesto_id.ids))
            self.reforma_ids = self.reforma_ids.filtered(lambda ref: ref.presupuesto_id.id not in eliminados)
        else:
            self.reforma_ids = self.reforma_ids.union(self.reforma_ingreso_ids)
        # Verifica si algun registor esta incorrecto
        for reforma in self.reforma_ingreso_ids:
            if not reforma.incorrecto and reforma.valor_reforma <= 0.0:
                reforma.incorrecto = True

    @api.constrains('fecha_documento', 'fecha_informe', 'fecha_acta', 'fecha_resolucion')
    def validar_fechas_reforma(self):
        for record in self:
            cod_clase = record.clase_reforma_id.codigo
            if cod_clase == COD_CLA_TRI or cod_clase == COD_CLA_TRE:
                if record.fecha_documento and record.fecha_documento > record.fecha:
                    raise ValidationError("La fecha del documento debe ser menor o igual a la fecha actual")
            else:
                if record.fecha_informe and record.fecha_informe > record.fecha:
                    raise ValidationError("La fecha del informe debe ser menor o igual a la fecha actual")

                if record.fecha_acta:
                    if record.fecha_informe:
                        if record.fecha_acta > record.fecha_informe:
                            raise ValidationError("La fecha del acta debe ser menor o igual a la fecha del informe")
                    else:
                        raise ValidationError("Debe seleccionar la fecha de informe antes que la de acta")

                if record.fecha_resolucion:
                    if record.fecha_acta:
                        if record.fecha_resolucion > record.fecha_acta:
                            raise ValidationError("La fecha de resolucion debe ser menor o igual a la fecha del acta")
                    else:
                        raise ValidationError("Debe seleccionar la fecha de acta antes que la de resolucion")

    @api.constrains('reforma_ids')
    def validar_reformas(self):
        for record in self:
            if len(record.reforma_ids) >= 2:
                # Realiza las validaciones de cada reforma
                self.validar_reforma(record)
            else:
                raise ValidationError("Debe haber almenos dos items presupuestarios para reformar")

    def validar_reforma(self, record):
        cod_clase = record.clase_reforma_id.codigo
        if cod_clase == COD_CLA_TRI:
            self.validar_reforma_cuadrado(record.reforma_ids)
            self.validar_grupos_presupuesto(record.reforma_ids)
            self.validar_porcentage_grupos(record.reforma_ids)
        elif cod_clase == COD_CLA_TRE:
            self.validar_reforma_cuadrado(record.reforma_ids)
            self.validar_grupos_presupuesto(record.reforma_ids, True)
            #self.validar_estructura(record.reforma_ids, diminuciones)
            self.validar_porcentage_grupos(record.reforma_ids)
        elif cod_clase == COD_CLA_SCN:
            pass
        elif cod_clase == COD_CLA_SCA:
            pass
        elif cod_clase == COD_CLA_RC:
            pass

    def validar_estructura(self, reformas, disminuciones):
        """
            Valid que haya almenos unaestructura diferente en
        """
        for disminucion in disminuciones:
            # Obtiene la estructura de disminucion
            reforma = next(filter(lambda r: r.cod_item == disminucion, reformas))
            programa_id = str(reforma.producto_institucional_id.id)
            proyecto_id = str(reforma.proyecto_id.id)
            activida_id = str(reforma.actividad_id.id)
            codigo_disminucion = programa_id + proyecto_id + activida_id
            estructura = {codigo_disminucion: 1}
            incrementos = disminuciones[disminucion][1]
            for incremento in incrementos:
                reforma = next(filter(lambda r: r.cod_item == incremento, reformas))
                programa_id = str(reforma.producto_institucional_id.id)
                proyecto_id = str(reforma.proyecto_id.id)
                activida_id = str(reforma.actividad_id.id)
                codigo_incremento = programa_id + proyecto_id + activida_id
                if estructura.get(codigo_incremento):
                    estructura[codigo_incremento] += 1
                else:
                    estructura[codigo_incremento] = 1
            if estructura[codigo_disminucion] > 1:
                items_financiados = json.dumps(incrementos)
                raise ValidationError("El item [ {0} ] solo puede financiar presupuestos con diferente estructura -> "
                                      "[ Items financiados: {1} ]".format(disminucion, items_financiados))

    def obtener_codigos_invalidas(self, codigo):
        """
            Valid que haya almenos unaestructura diferente en
        """
        no_permitidos = []
        # Obtiene el item actual
        reforma = next(filter(lambda r: r.presupuesto_id.item_id.codigo == codigo, self.reforma_ids))
        programa_id = str(reforma.producto_institucional_id.id)
        proyecto_id = str(reforma.proyecto_id.id)
        activida_id = str(reforma.actividad_id.id)
        codigo_incremento = programa_id + proyecto_id + activida_id
        for disminucion in self.reforma_ids:
            # Obtiene la estructura de disminucion
            if not disminucion.es_incremento:
                programa_id = str(disminucion.producto_institucional_id.id)
                proyecto_id = str(disminucion.proyecto_id.id)
                activida_id = str(disminucion.actividad_id.id)
                codigo_disminucion = programa_id + proyecto_id + activida_id
                if codigo_disminucion == codigo_incremento:
                    no_permitidos.append(disminucion.item_id.codigo)
        # retorna los no permitidos
        return no_permitidos

    def validar_reforma_cuadrado(self, reformas):
        """
            Valid que la suma de incrementos sea iual a la suma de disminuciones
        """
        # Valida si las sumas son iguales y diferentes de 0.0
        suma_incremento = sum([re.valor_reforma for re in reformas if re.es_incremento])
        suma_disminucion = sum([re.valor_reforma for re in reformas if not re.es_incremento])
        if suma_disminucion <= 0 and suma_incremento <= 0:
            raise ValidationError(_("La reforma presupuestaria debe sumar un valor mayor a $0.0"))
        elif suma_incremento != suma_disminucion:
            raise ValidationError(
                _("La reforma presupuestaria debe estar cuadrada [ $incrementos = $disminuciones ]"))

    def validar_grupos_presupuesto(self, reformas, validar_estructura=False):
        """
            Valida los grupos permitidos de incremento y decremento
        """
        # Obtiene las reformas de disminucion
        disminuciones = {}
        for disminucion in reformas.filtered(lambda r: not r.es_incremento):
            disminuciones[disminucion.presupuesto_id.item_id.codigo] = [disminucion.valor_reforma, []]
        # Obtiene las reformas de incremento
        incrementos = reformas.filtered(lambda r: r.es_incremento)\
            .sorted(lambda r: r.presupuesto_id.item_id.tipo_item_id.codigo)
        for incremento in incrementos:
            cod_item = incremento.presupuesto_id.item_id.codigo
            if not self.validar_grupo_incremento(incremento, disminuciones, validar_estructura):
                raise ValidationError("El item [ " + cod_item + " ] no tiene items corectos de dismincion")
        if validar_estructura:
            return disminuciones

    def verificar_item_disminucion(self, codigo_item, disminuciones, disminuciones_gn, saldo_incremento):
        """
            Valida si existe un item de dismincuion
        """
        def verificar_valor(disminuciones_g, saldo, tipo=1):
            """
                Verficia si hay un valor igual, mayor o menor de disminucio
            """
            # Verifica si hay un item con igual valor de incremento
            saldo_nuevo = saldo
            for disminucion in disminuciones_g:
                saldo_disminucion = disminuciones[disminucion][0]
                if saldo_disminucion > 0.0:
                    if tipo == 1 and saldo_disminucion == saldo:
                        disminuciones[disminucion][0] = 0.0
                        disminuciones[disminucion][1].append(codigo_item)
                        return True, 0.0
                    if tipo == 2 and saldo_disminucion > saldo:
                        disminuciones[disminucion][0] -= saldo
                        disminuciones[disminucion][1].append(codigo_item)
                        return True, 0.0
                    if tipo == 3 and saldo_disminucion <= saldo_nuevo:
                        saldo_nuevo -= saldo_disminucion
                        disminuciones[disminucion][0] = 0.0
                        disminuciones[disminucion][1].append(codigo_item)
            # Retorna el resultado en el tercer caso
            if tipo == 3 and saldo_nuevo < saldo:
                return True, saldo_nuevo
            else:
                return False, saldo_nuevo

        # Verifica si hay un grupo con igual valor
        saldo_actual = saldo_incremento
        igual_valor = verificar_valor(disminuciones_gn, saldo_actual)
        if igual_valor[0]:
            return igual_valor
        else:
            # Verifica si hay un grupo con mayor valor
            mayor_valor = verificar_valor(disminuciones_gn, saldo_actual, 2)
            if mayor_valor[0]:
                return mayor_valor
            else:
                # Verifica si hay un grupo con menor valor
                menor_valor = verificar_valor(disminuciones_gn, saldo_actual, 3)
                if menor_valor[0] and menor_valor[1] == 0.0:
                    return menor_valor
                # Actualiza el saldo
                saldo_actual = menor_valor[1]
        return False, saldo_actual

    def verificar_regla_disminucion_grupo(self, codigo_item, disminuciones, saldo_incremento, permitidos=[], no_permitidos=[]):
        """
            Verifica si un item tiene los items de disminucion
        """
        def filtro_reforma_item(codigo, permitido):
            if codigo.startswith(permitido):
                for no_permitido in no_permitidos:
                    if codigo.startswith(no_permitido):
                        return False
                return disminuciones[codigo][0] > 0.0
            else:
                return False

        # Busca si en las disminucion hay un grupos GN
        saldo_actual = saldo_incremento
        for permitido in permitidos:
            disminuciones_gs = list(filter(lambda codigo: filtro_reforma_item(codigo, permitido), disminuciones))
            if disminuciones_gs:
                valido = self.verificar_item_disminucion(codigo_item, disminuciones, disminuciones_gs, saldo_actual)
                if valido[0] and valido[1] == 0.0:
                    return True
                else:
                    saldo_actual = valido[1]
        return False

    def validar_grupo_incremento(self, incremento, disminuciones, validar_estructura):
        """
        Valida que el itemd e incrmeento tenga iems de disminucion
        """
        cod_item = incremento.presupuesto_id.item_id.codigo
        cod_grupo = incremento.presupuesto_id.item_id.tipo_item_id.codigo
        saldo_actual = incremento.valor_reforma
        if cod_grupo == COD_GRUPO_5:
            grupos_permitidos = [COD_GRUPO_51, COD_GRUPO_5, COD_GRUPO_6]
            grupos_no_permitidos = []
            if validar_estructura:
                grupos_no_permitidos += self.obtener_codigos_invalidas(cod_item)
            return self.verificar_regla_disminucion_grupo(
                cod_item, disminuciones, saldo_actual, grupos_permitidos, grupos_no_permitidos)
        elif cod_grupo == COD_GRUPO_6:
            grupos_permitidos = [COD_GRUPO_61, COD_GRUPO_6, COD_GRUPO_5]
            grupos_no_permitidos = []
            if validar_estructura:
                grupos_no_permitidos += self.obtener_codigos_invalidas(cod_item)
            return self.verificar_regla_disminucion_grupo(
                cod_item, disminuciones, saldo_actual, grupos_permitidos, grupos_no_permitidos)
        elif cod_grupo == COD_GRUPO_7:
            grupos_permitidos = [COD_GRUPO_71, COD_GRUPO_7, COD_GRUPO_8, COD_GRUPO_9, COD_GRUPO_6, COD_GRUPO_5]
            grupos_no_permitidos = []
            if validar_estructura:
                grupos_no_permitidos += self.obtener_codigos_invalidas(cod_item)
            return self.verificar_regla_disminucion_grupo(
                cod_item, disminuciones, saldo_actual, grupos_permitidos, grupos_no_permitidos)
        elif cod_grupo == COD_GRUPO_8:
            grupos_permitidos = [COD_GRUPO_8, COD_GRUPO_7, COD_GRUPO_9, COD_GRUPO_6, COD_GRUPO_5]
            grupos_no_permitidos = []
            if validar_estructura:
                grupos_no_permitidos += self.obtener_codigos_invalidas(cod_item)
            return self.verificar_regla_disminucion_grupo(
                cod_item, disminuciones, saldo_actual, grupos_permitidos, grupos_no_permitidos)
        elif cod_grupo == COD_GRUPO_9:
            grupos_permitidos = [COD_GRUPO_9, COD_GRUPO_6,  COD_GRUPO_5]
            grupos_no_permitidos = []
            if validar_estructura:
                grupos_no_permitidos += self.obtener_codigos_invalidas(cod_item)
            return self.verificar_regla_disminucion_grupo(
                cod_item, disminuciones, saldo_actual, grupos_permitidos, grupos_no_permitidos)
        return False

    def validar_porcentage_grupos(self, reformas):
        """
            Valida que lso grupos sigan amnteniendo sus porcentajes
        """
        # Obtiene los items de los grupos de egreso
        presupuestos = reformas.filtered(lambda r: r.presupuesto_id.item_id.tipo_item_id.codigo in CODS_GRUPO_EGRESO)
        if len(presupuestos):
            seleccionados = presupuestos.presupuesto_id.item_id.ids
            # Query que suma los presupuesto de todos los grupos.
            self.env.cr.execute("""select t.codigo as codigo, sum(COALESCE(p.valor_codificado, 0)) as suma 
                                   from pre_presupuesto p
                                       join pre_partida p1 on p1.id = p.partida_id and p1.state = %s
                                       join ges_cat_cue_item i on i.id = p.item_id and 
                                                                  i.transaccional = TRUE and i.id not in %s
                                       join ges_cat_cue_tipoitem t on t.id = i.tipo_item_id and t.codigo in %s
                                   group by t.codigo""", (EST_APROBADO, tuple(seleccionados), tuple(CODS_GRUPO_EGRESO)))
            suma_grupos = self.env.cr.dictfetchall()

            def sumar_codificado_grupo(grupo):
                """
                Suma los nuevos codificados del grupo
                """
                reformas_grupo = presupuestos\
                    .filtered(lambda r: r.presupuesto_id.item_id.tipo_item_id.codigo == grupo)
                suma_codificiado = 0.0
                for reforma in reformas_grupo:
                    modiicado = reforma.presupuesto_id.valor_modificado + \
                                (reforma.valor_reforma if reforma.es_incremento else reforma.valor_reforma * (-1))
                    suma_codificiado += reforma.presupuesto_id.valor + modiicado
                return suma_codificiado

            # Realiza el porcenaje de los grupos
            total_grupos = {}
            total_egresos = 0.0
            for grupo in CODS_GRUPO_EGRESO:
                codifocado_grupo = sumar_codificado_grupo(grupo)
                total_grupos[grupo] = codifocado_grupo
                # Obtiene la suma anterior
                anterior = next(filter(lambda g: g['codigo'] == grupo, suma_grupos), None)
                if anterior:
                    total_grupos[grupo] += anterior['suma']
                # Suma los totales
                total_egresos += total_grupos[grupo]

            # Valida si el G5, G6, G9 y G7 se siguen manteneiendo
            porcentaje_g5 = round(total_grupos[COD_GRUPO_5] * 100 / total_egresos, 2)
            porcentaje_g6 = round(total_grupos[COD_GRUPO_6] * 100 / total_egresos, 2)
            porcentaje_g9 = round(total_grupos[COD_GRUPO_9] * 100 / total_egresos, 2)
            if (porcentaje_g5 + porcentaje_g6 + porcentaje_g9) <= 30:
                porcentaje_g7 = round(total_grupos[COD_GRUPO_7] * 100 / total_egresos, 2)
                if porcentaje_g7 < 70:
                    raise ValidationError("El porcentage de su gasto de inversion es menor al 70%")
            else:
                raise ValidationError("El porcentage de su gasto corriente supera el 30%")

    @api.model
    def create(self, vals_list):
        # Agrega el estado por defecto
        vals_list['state'] = 'registrado'
        vals_list['codigo'] = compute_default_codigo(self, 3)
        if vals_list.get('reforma_egreso_ids'):
            del vals_list['reforma_egreso_ids']
        if vals_list.get('reforma_ingreso_ids'):
            del vals_list['reforma_ingreso_ids']
        # Elimina los registros de las listas adicionales
        return super(Reformar, self).create(vals_list)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Reforma(models.Model):
    _name = 'pre.reforma'
    _description = 'Presupuesto - Reforma'

    currency_id = fields.Many2one('res.currency', "Currency")
    # Valores de la reforma
    valor_incremento = fields.Monetary(store=False, required=True,
                                       default=lambda self: self.valor_reforma if self.es_incremento else 0.0)
    valor_disminucion = fields.Monetary(store=False, required=True,
                                        default=lambda self: 0.0 if self.es_incremento else self.valor_reforma)

    es_incremento = fields.Boolean("Incremento", required=True, default=False)
    valor_reforma = fields.Monetary('Valor reforma', required=True, help='Valor reforma')
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', store=False,
                                       default=lambda self: self.reformar_id.centro_gestor_id)
    presupuesto_id = fields.Many2one('pre.presupuesto', string='Presupuesto', required=True, help='Presupuesto')
    reformar_id = fields.Many2one('pre.reformar', string='Reforma', help='Reforma')

    # Item y enlace
    item_id = fields.Many2one(related="presupuesto_id.item_id", store=False, string='Presupuesto',
                              help='Item presupuestario', required=True, readonly=False)
    enlace_id = fields.Many2one(related="presupuesto_id.enlace_id", store=False, string='Enlace PC', help='Enlace PC')

    # Producto y proyecto
    producto_institucional_id = fields\
        .Many2one(store=False, readonly=False, help="Producto institucional",
                  related='presupuesto_id.partida_id.obra_tarea_id.actividad_id.producto_institucional_id')
    proyecto_id = fields\
        .Many2one(store=False, readonly=False, help="Proeycto institucional",
                  related='presupuesto_id.partida_id.obra_tarea_id.actividad_id.proyecto_id')

    # Obra y tarea
    actividad_id = fields.Many2one(related='presupuesto_id.partida_id.obra_tarea_id.actividad_id', store=False,
                                   readonly=False, help='Actividad')
    obra_tarea_id = fields.Many2one(related='presupuesto_id.partida_id.obra_tarea_id', store=False, readonly=False,
                                    help='Obra y Tarea')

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

    saldo_comprometer = fields.Monetary(store=True, readonly=True)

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

    # Atributos de vista
    is_tra_int = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tra_int)
    is_tra_ext = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tra_ext)
    is_tra_sca = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tra_sca)
    is_tra_scn = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tra_scn)
    is_tra_rc = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tra_rc)
    is_tipo_egr = fields.Boolean(store=False, default=lambda self: self.reformar_id.is_tipo_egr)

    # Atributos de calculo
    incorrecto = fields.Boolean(store=False)
    bloquear_incremento = fields.Boolean(store=False)
    bloquear_disminucion = fields.Boolean(store=False)
    cambios_fiels = [[None, None, None, None],
                     [None, None],
                     [None, None, None, None],
                     None]

    _sql_constraints = [
        ('ref_pre_uk', 'unique (reformar_id, presupuesto_id)',
         'No puede reformar el mismo item dos veces en la misma reforma presupuestaria'),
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

    @api.depends('proyecto_id', 'obra_tarea_id', 'actividad_id')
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

    @api.onchange('reformar_id')
    def cambio_reforma(self):
        domain = {}
        if self.reformar_id:
            # Agrega los datos de validacion
            self.centro_gestor_id = self.reformar_id.centro_gestor_id
            self.cod_tipo_presupuesto = self._context.get('cod_tipo_presupuesto')
            if self.cod_tipo_presupuesto:
                self.is_tipo_egr = self.cod_tipo_presupuesto == COD_TIP_EGR
            else:
                self.is_tipo_egr = self.reformar_id.is_tipo_egr
            # Valida el tipo de item
            if self.is_tipo_egr:
                if self._context.get('manter_estructura', False):
                    self.agregar_estructura_egreso()
                self.cod_tipo_presupuesto = COD_TIP_EGR
                seleccionado = self.reformar_id.reforma_egreso_ids.presupuesto_id.ids
            else:
                if self._context.get('manter_estructura', False):
                    self.agregar_estrucutra_ingreso()
                self.cod_tipo_presupuesto = COD_TIP_ING
                seleccionado = self.reformar_id.reforma_ingreso_ids.presupuesto_id.ids
            # Agrega los tipos transacciones
            self.agregar_tipos_reformas()
            # Verfica el tipo de transaferencia
            if self.reformar_id.is_tra_int:
                # Agrega la estructura inicial
                self.producto_institucional_id = self.reformar_id.producto_institucional_id
                self.proyecto_id = self.reformar_id.proyecto_id
                self.actividad_id = self.reformar_id.actividad_id.id
            else:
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
                                        ('partida_id.tipo_id.codigo', '=', self.cod_tipo_presupuesto),
                                        ('partida_id.obra_tarea_id', '=', self.obra_tarea_id.id),
                                        ('partida_id.organismo_id', '=', self.organismo_id.id),
                                        ('partida_id.fuente_id', '=', self.fuente_id.id),
                                        ('partida_id.parroquia_id', '=', self.parroquia_id.id),
                                        ('partida_id.state', '=', EST_APROBADO)]
        else:
            self.producto_institucional_id = False
            domain['producto_institucional_id'] = [('id', '=', None)]
        # Retorna el dominio del producto
        return {'domain': domain}

    def agregar_tipos_reformas(self):
        # Agrega los tipos transacciones
        self.is_tra_int = self.reformar_id.is_tra_int
        self.is_tra_ext = self.reformar_id.is_tra_ext
        self.is_tra_scn = self.reformar_id.is_tra_scn
        self.is_tra_sca = self.reformar_id.is_tra_sca
        self.is_tra_rc = self.reformar_id.is_tra_rc
        # Agrega el tipo de reforma
        self.es_incremento = self.is_tra_scn or self.is_tra_sca

    def agregar_estructura_egreso(self):
        seleccionados = self.reformar_id.reforma_egreso_ids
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

    def agregar_estrucutra_ingreso(self):
        seleccionados = self.reformar_id.reforma_ingreso_ids
        if len(seleccionados) >= 2:
            ultimo = seleccionados[-2]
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
                partidas = self.env['pre.partida']\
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
        domain_item = {}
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

                # Agrega los filtros del item
                if self.is_tipo_egr:
                    anteriores = self.reformar_id.reforma_egreso_ids.presupuesto_id
                else:
                    anteriores = self.reformar_id.reforma_ingreso_ids.presupuesto_id
                seleccionados = list(set(anteriores.ids).intersection(presupuestos.ids))
                presupuestos_selected = [pre.item_id.id for pre in
                                         list(filter(lambda p: p.id in seleccionados, anteriores)) if pre.item_id]

                # Agrega los filtros del item
                domain_item['item_id'] = [('id', 'in', presupuestos.item_id.ids),
                                          ('id', 'not in', presupuestos_selected),
                                          ('transaccional', '=', True)]

            # Agrega los datos de estructura
            self.cambios_fiels[2][3] = parroquia_id
        else:
            self.item_id = False
            domain_item['item_id'] = [('id', '=', None)]
        # Retorna el domain
        return {'domain': domain_item}

    @api.onchange('item_id')
    def cambio_item_presupuesto(self):
        if self.item_id:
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
            # Verifica si hay un presupuesto
            if presupuesto_id:
                self.presupuesto_id = presupuesto_id
            else:
                raise ValidationError("Error item presupuestario no encontrado")
        else:
            self.enlace_id = False
            self.limpiar_valores_calculados()

    @api.onchange('presupuesto_id')
    def cambio_presupuesto(self):
        if self.presupuesto_id:
            # Valida el prepuesto
            seleccionado = self.reformar_id.reforma_ids\
                .filtered(lambda p: p.presupuesto_id.id == self.presupuesto_id.id)
            if len(seleccionado) >= 2:
                raise ValidationError("No puede reformar el mismo item dos veces en el mismo comprobante")
            else:
                self.validar_presupuesto()
                self.limpiar_valores_calculados()
                self.saldo_comprometer = self.presupuesto_id.saldo_comprometer
        else:
            self.item_id = False
            self.enlace_id = False
            self.limpiar_valores_calculados()

    def limpiar_valores_calculados(self):
        self.valor_reforma = 0.0
        self.valor_incremento = 0.0
        self.valor_disminucion = 0.0
        self.saldo_comprometer = 0.0

    def validar_presupuesto(self):
        # Valida el tipo item
        if self.validar_regla_grupo(COD_GRUPO_5, COD_GRUPO_51):
            self.bloquear_incremento = True
            self.bloquear_disminucion = False
        else:
            if self.validar_regla_grupo(COD_GRUPO_6, COD_GRUPO_61):
                self.bloquear_incremento = True
                self.bloquear_disminucion = False
            else:
                if self.validar_regla_grupo(COD_GRUPO_7, COD_GRUPO_71):
                    self.bloquear_incremento = True
                    self.bloquear_disminucion = False
                else:
                    if self.presupuesto_id.saldo_comprometer == 0.0 or \
                            self.presupuesto_id.item_id.codigo.startswith(COD_GRUPO_75):
                        self.bloquear_incremento = False
                        self.bloquear_disminucion = True
                    else:
                        self.bloquear_incremento = False
                        self.bloquear_disminucion = False

    def validar_regla_grupo(self, grupo, sub_grupo):
        item_id = self.presupuesto_id.item_id
        if item_id.tipo_item_id.codigo == grupo:
            if item_id.codigo.startswith(sub_grupo):
                saldo_debengar = self.presupuesto_id.saldo_debengar
                saldo_comprometer = self.presupuesto_id.saldo_comprometer
                if saldo_comprometer == 0:
                    raise ValidationError("El saldo por compromerter debe ser mayor a $0.00")
                elif saldo_comprometer == saldo_debengar:
                    return True
                else:
                    raise ValidationError("El saldo por compromerter no es igual al saldo por debengar -> [SxC: $" +
                                          str(saldo_comprometer) + " | SxD: $" + str(saldo_debengar) + "]")
        return False

    @api.onchange('valor_incremento')
    def cambio_valor_incremento(self):
        if self.presupuesto_id and self.valor_incremento > 0.0:
            self.es_incremento = True
            self.valor_disminucion = 0.0
            self.valor_reforma = self.valor_incremento
        else:
            self.valor_incremento = 0.0

    @api.onchange('valor_disminucion')
    def cambio_valor_disminucion(self):
        if self.presupuesto_id and self.valor_disminucion > 0:
            self.es_incremento = False
            self.valor_incremento = 0.0
            self.valor_reforma = self.valor_disminucion
        else:
            self.valor_disminucion = 0.0

    @api.onchange('valor_reforma')
    def cambio_valor_reforma(self):
        mensaje = ""
        if self.presupuesto_id:
            if self.valor_reforma <= 0.0:
                self.incorrecto = True
                mensaje = "El valor de {0} no puede ser $0.00"\
                    .format('incremento' if self.es_incremento else 'disminucion')
            elif self.valor_reforma > 0:
                if self.es_incremento:
                    self.incorrecto = False
                else:
                    if self.valor_reforma > self.presupuesto_id.saldo_comprometer:
                        self.incorrecto = True
                        mensaje = "El valor de disminucion no puede ser mayor al sado por comprometer -> [SxC: ${0}]".\
                            format(self.presupuesto_id.saldo_comprometer)
                    else:
                        self.incorrecto = False
        else:
            self.valor_reforma = 0.0
        # Retorna el mensaje de error
        if mensaje and self.incorrecto:
            return {'warning': {'title': "Error de valor", 'message': mensaje, 'type': 'notification'}}

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.presupuesto_id.item_id.codigo) + ' ' + str(
                record.presupuesto_id.item_id.descripcion)))
        return result
