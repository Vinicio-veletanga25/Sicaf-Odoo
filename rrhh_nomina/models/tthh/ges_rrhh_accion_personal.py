# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models, exceptions
from lxml import etree
from datetime import date
from datetime import datetime


class AccionPersonal(models.Model):
    _name = 'ges.rrhh.accionpersonal'
    _description = 'Gestion RRHH - Acción de Personal'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 3), size=8)
    fecha_actual = fields.Date(
        'Fecha Actual', required=True, readonly=True, store=False, default=lambda self: date.today())
    tipo_accion = fields.Selection([('decreto', 'DECRETO'), ('acuerdo', 'ACUERDO'), (
        'resolucion', 'RESOLUCIÓN')], 'Tipo de Acción', default='resolucion', required=True, help='Información General: Tipo de Acción')
    anexo_res = fields.Binary('Hipertexto / Anexo en caso de Resolución',
                              help='Información General: Anexo de Resolución')
    seleccion = fields.Char('Tipo de Tramite', required=True,
                            help='Información general: Tipo de Tramite')
    tipo_seleccion1 = fields.Selection([('ingreso', 'INGRESO'), ('nombramiento', 'NOMBRAMIENTO'), ('ascenso', 'ASCENSO'), ('subrogacion', 'SUBROGACIÓN'), (
        'encargo', 'ENCARGO'), ('vacaciones', 'VACACIONES')], 'Tipo de Tramite 1', store=False, help='Información General: Tipo de Tramite', default=lambda self: buscar_tipo1(self))
    tipo_seleccion2 = fields.Selection([('traslado', "TRASLADO"), ('traspaso', 'TRASPASO'), ('cambio_administrativo', 'CAMBIO ADMINISTRATIVO'), ('intercambio', 'INTERCAMBIO'), (
        'comision_servicios', 'COMISIÓN DE SERVICIOS'), ('licencia', 'LICENCIA')], 'Tipo de Tramite 2', store=False, help='Informacion general: Tipo de Tramite', default=lambda self: buscar_tipo2(self))
    tipo_seleccion3 = fields.Selection([('revalorizacion', 'REVALORIZACIÓN'), ('reclasificacion', 'RECLASIFICACIÓN'), ('ubicacion', 'UBICACIÓN'), (
        'reintegro', 'REINTEGRO'), ('restitucion', 'RESTITUCIÓN'), ('renuncia', 'RENUNCIA')], 'Tipo de Tramite 3', store=False, help='Informacion general: Tipo de Tramite', default=lambda self: buscar_tipo3(self))
    tipo_seleccion4 = fields.Selection([('supresion', 'SUPRESIÓN'), ('destitucion', 'DESTITUCIÓN'), ('remocion', 'REMOCIÓN'), (
        'jubilacion', 'JUBILACION'), ('otro', 'OTRO')], 'Tipo de Tramite 4', store=False, help='Informacion general: Tipo de Tramite', default=lambda self: buscar_tipo4(self))
    otro = fields.Char(
        'Otro', help='Información general: Tipo de Tramite en caso de existir otro')
    fecha_accion = fields.Date(
        'Fecha', required=True, default=lambda self: date.today())
    numero_tipo = fields.Char('Número de Resolución')
    codigo_personal = fields.Many2one(
        'ges.rrhh.personal', 'Empleado', required=True)
    cedula = fields.Char(
        related='codigo_personal.codigo_empleado.numero_identificacion', readonly=True, store=False)
    nombres = fields.Char(
        related='codigo_personal.codigo_empleado.nombres', store=False, readonly=True)
    apellidos = fields.Char(
        related='codigo_personal.codigo_empleado.apellidos', store=False, readonly=True)
    numero_afiliacion = fields.Char('Número de Afiliciación', required=False)
    fecha_rige = fields.Date('Rige a partir de: ',
                             required=True, default=lambda self: date.today())
    explicacion = fields.Text('Descripción: ', required=True)
    sit_act_puesto = fields.Many2one(
        'ges.rrhh.planificacion', string="Planificación Actual Puesto", readonly=True)
    sa_puesto = fields.Char(
        related="sit_act_puesto.nombre_cargo", store=False, readonly=True)
    sa_proceso = fields.Char(
        related="sit_act_puesto.nivel_padre_id.descripcion", store=False, readonly=True)
    sa_subproceso = fields.Char(
        related="sit_act_puesto.descripcion", store=False, readonly=True)
    sa_lugar_trabajo = fields.Many2one(
        'ges.cat.geo.canton', 'Lugar Trabajo Actual')
    sa_rem_mensual = fields.Float(
        "Remuneración Mensual", readonly=True, store=False, default=lambda self: self.codigo_personal.rmu_sueldo)
    sa_par_presupuestaria = fields.Char(
        "Partida Presupuestaria", readonly=True, store=False, default=lambda self: self.codigo_personal.codigo_distributivo.partida_codigo.codigo)
    sit_pro_puesto = fields.Many2one(
        'ges.rrhh.planificacion', string="Planificación Actual Puesto")
    sp_puesto = fields.Char("Planificación Propuesta Puesto", store=False, readonly=True,
                            default=lambda self: agregar_letra(self))
    sp_proceso = fields.Char(
        related="sit_pro_puesto.nivel_padre_id.descripcion", store=False)
    sp_subproceso = fields.Char(
        related="sit_pro_puesto.descripcion", store=False)
    sp_lugar_trabajo = fields.Many2one(
        'ges.cat.geo.canton', 'Lugar Trabajo Propuesto')
    sp_rem_mensual = fields.Float("Remuneración Mensual", store=False, default=lambda self: self.env['ges.rrhh.partida'].search(
        [('planificacion_codigo', '=', self.sit_pro_puesto.id)]).rmu_sueldo)
    sp_par_presupuestaria = fields.Char("Partida Presupuestaria", store=False, default=lambda self: self.env['ges.rrhh.partida'].search(
        [('planificacion_codigo', '=', self.sit_pro_puesto.id)]).codigo)
    jefe_id = fields.Many2one('ges.rrhh.empleado', readonly=True, store=True, default=lambda self: compute_jefe(
        self))
    jefe_nombres = fields.Char(
        related='jefe_id.nombres', readonly=True, store=False)
    jefe_apellidos = fields.Char(
        related='jefe_id.apellidos', readonly=True, store=False)
    user = fields.Many2one('res.users', store=True,
                           required=True, default=lambda self: self.env.user)
    usuario_actual = fields.Char(
        related='user.name', string="Usuario", store=False, readonly=True)
    numero_caucion = fields.Char("Número de Caución", required=True)
    state = fields.Selection([('base', 'BASE'), ('registrado', 'REGISTRADO'), (
        'solicitado', 'SOLICITADO'), ('aprobado', 'APROBADO')], 'Estado', default="base")

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
        return result

    def action_send_notification(self):
        try:
            channel_obj = self.env['mail.channel']
            channel_id = channel_obj.search(
                [('id', '=', 10)])
            ap = list(self.env['ges.rrhh.accionpersonal'].search([]))
            for acper in ap:
                res = date.today()-acper.fecha_accion
                channel_id.message_post(
                    subject="Notificacion",
                    body="La persona {} lleva {} días".format(
                        acper.codigo_personal.codigo_empleado.nombres+" "+acper.codigo_personal.codigo_empleado.apellidos, str(res.days)),
                    message_type='comment',
                    subtype='mail.mt_comment',
                )
        except Exception as e:
            print(e)

    @api.model
    def create(self, values):
        ap = list(self.env['ges.rrhh.accionpersonal'].search([]))
        res1 = False
        res2 = False
        res3 = False
        res4 = False
        for acper in ap:
            if acper.tipo_accion == values['tipo_accion']:
                res1 = True
                if acper.codigo_personal.id == values['codigo_personal']:
                    res2 = True
                    if acper.seleccion == values['seleccion']:
                        res3 = True
        if res1 and res2 and res3:
            raise exceptions.Warning(
                "Validación Acción de Personal-> El Empleado ya tiene está acción.")
        else:
            return super(AccionPersonal, self).create(values)


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    fecha = date.today()
    anio = str(fecha.year)
    numero = str(int(listado[-1].codigo.split('-')[1] if listado else '0') + 1)
    return anio+"-"+numero.zfill(tam)


def agregar_letra(self):
    sel = self.seleccion
    res = ""
    if sel:
        if sel == 'SUBROGACIÓN':
            res = self.sit_pro_puesto.nombre_cargo + " (S)"
        elif sel == 'ENCARGO':
            res = self.sit_pro_puesto.nombre_cargo + " (E)"
        else:
            res = self.sit_pro_puesto.nombre_cargo
    return res


def buscar_tipo1(self):
    sel = self.seleccion
    res = ""
    if sel:
        if sel == 'INGRESO':
            res = "ingreso"
        elif sel == "NOMBRAMIENTO":
            res = "nombramiento"
        elif sel == 'ASCENSO':
            res = "ascenso"
        elif sel == "SUBROGACIÓN":
            res = "subrogacion"
        elif sel == 'ENCARGO':
            res = "encargo"
        elif sel == "VACACIONES":
            res = "vacaciones"
    return res


def buscar_tipo2(self):
    sel = self.seleccion
    res = ""
    if sel:
        if sel == 'TRASLADO':
            res = "traslado"
        elif sel == "TRASPASO":
            res = "traspaso"
        elif sel == "CAMBIO ADMINISTRATIVO":
            res = "cambio_administrativo"
        elif sel == "INTERCAMBIO":
            res = "intercambio"
        elif sel == "COMISIÓN DE SERVICIOS":
            res = "comision_servicios"
        elif sel == "LICENCIA":
            res = "licencia"
    return res


def buscar_tipo3(self):
    sel = self.seleccion
    res = ""
    if sel:
        if sel == 'REVALORIZACIÓN':
            res = "revalorizacion"
        elif sel == "RECLASIFICACIÓN":
            res = "reclasificacion"
        elif sel == 'UBICACIÓN':
            res = "ubicacion"
        elif sel == "REINTEGRO":
            res = "reintegro"
        elif sel == 'RESTITUCIÓN':
            res = "restitucion"
        elif sel == "RENUNCIA":
            res = "renuncia"
    return res


def buscar_tipo4(self):
    sel = self.seleccion
    res = ""
    if sel:
        if sel == 'SUPRESIÓN':
            res = "supresion"
        elif sel == "DESTITUCIÓN":
            res = "destitucion"
        elif sel == "REMOCIÓN":
            res = "remocion"
        elif sel == "JUBILACIÓN":
            res = "jubilacion"
        elif sel == "OTRO":
            res = "otro"
    return res


def compute_jefe(self):
    planificacion = self.env['ges.rrhh.planificacion'].search(
        [('es_jefe', '=', 'True'), ('es_uath', '=', 'True')])
    partida = self.env['ges.rrhh.partida'].search(
        [('planificacion_codigo', '=', planificacion.codigo)])
    personal = self.env['ges.rrhh.personal'].search(
        [('codigo_distributivo.partida_codigo', '=', partida.id)])
    if personal.codigo == False:
        planificacion = list(self.env['ges.rrhh.planificacion'].search(
            [('es_jefe', '=', 'True')]))
        for i in planificacion:
            if i.nivel_padre_id.descripcion == i.descripcion:
                partida = self.env['ges.rrhh.partida'].search(
                    [('planificacion_codigo', '=', i.codigo)])
                personal = self.env['ges.rrhh.personal'].search(
                    [('codigo_distributivo.partida_codigo', '=', partida.id)])
    return personal.codigo_empleado
