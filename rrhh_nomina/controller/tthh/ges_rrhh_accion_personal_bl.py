from ...models.tthh import ges_rrhh_accion_personal
from odoo import api, exceptions
from datetime import date, datetime
# import re


class AccionPersonalController(ges_rrhh_accion_personal.AccionPersonal):

    def notificar(self, title, message):
        mess = {
            'title': title,
            'type': 'info',
            'message': message
        }
        return {'warning': mess}

    @api.onchange('tipo_accion')
    def _oc_tipo_accion(self):
        sel = self.tipo_accion
        if sel != "resolucion":
            self.anexo_res = False
            self.numero_tipo = False

    @api.onchange('fecha_accion')
    def _validar_fecha_accion(self):
        # fs = list(self.env['ges.rrhh.accionpersonal'].search(
        #     [], order="fecha_accion desc").mapped('fecha_accion'))
        # if fs:
        #     fuap = list(set(fs))[0]
        #     if self.fecha_accion < fuap:
        #         self.fecha_accion = fuap
        if self.fecha_accion and self.fecha_accion > date.today():
            self.fecha_accion = date.today()

    @ api.onchange('fecha_rige')
    def _validar_fecha_rige(self):
        if self.fecha_rige and self.fecha_rige < date.today():
            self.fecha_rige = date.today()

    def state_registrar(self):
        self.state = "registrado"

    def state_solicitar(self):
        self.state = "solicitado"

    def state_aprobar(self):
        self.state = "aprobado"

    def _validar_item(self):
        if self.codigo_personal:
            item = self.codigo_personal.codigo_distributivo.partida_codigo.item
            if item.codigo in ['51.05.10', '61.05.10', '71.05.10']:
                self._vaciar_datos_act()
                self.seleccion = False
                self.tipo_seleccion1 = False
                return True
            return False

    @ api.onchange('codigo_personal')
    def _buscar_empleado(self):
        if self._validar_item():
            self.codigo_personal = False
            return self.notificar('Validación!', 'El Item Presupuestario en la partida del empleado no configura una Acción de Personal')
        self.tipo_seleccion1 = False
        self.tipo_seleccion2 = False
        self.tipo_seleccion3 = False
        self.tipo_seleccion4 = False
        self.seleccion = False
        self._vaciar_datos_act()
        self._vaciar_datos_pro()

    # @api.constrains('numero_tipo')
    # def check_numero(self):
    #     for rec in self:
    #         if not(re.match("[A-Z]", rec.numero_tipo)):
    #             raise exceptions.ValidationError(
    #                 'Campo No. -> Solo puede ingresar letras mayusculas')

    @ api.onchange('tipo_seleccion1')
    def _des_tra1(self):
        sel = self.tipo_seleccion1
        if sel:
            self.tipo_seleccion2 = False
            self.tipo_seleccion3 = False
            self.tipo_seleccion4 = False
            self.otro = False
            self.seleccion = dict(
                self._fields['tipo_seleccion1'].selection).get(sel)
            if sel == "ingreso":
                self._vaciar_datos_act()
                self._cargar_sp()
            elif sel == "nombramiento" or sel == "ascenso" or sel == "vacaciones" or sel == "encargo" or sel == 'subrogacion':
                self._vaciar_datos_pro()
                self._cargar_sa()

    def _cargar_sa(self):
        distributivo = self.env['ges.rrhh.distributivo'].search(
            [('partida_codigo', '=', self.codigo_personal.codigo_distributivo.partida_codigo.codigo)])

        planificacion = self.env['ges.rrhh.planificacion'].search(
            [('nombre_cargo', '=', distributivo.cargo)])

        self.sit_act_puesto = planificacion
        self.sa_par_presupuestaria = self.codigo_personal.codigo_distributivo.partida_codigo.codigo
        self.sa_rem_mensual = self.codigo_personal.codigo_distributivo.partida_codigo.rmu_sueldo

    def _cargar_sp(self):
        distributivo = self.env['ges.rrhh.distributivo'].search(
            [('partida_codigo', '=', self.codigo_personal.codigo_distributivo.partida_codigo.codigo)])

        planificacion = self.env['ges.rrhh.planificacion'].search(
            [('nombre_cargo', '=', distributivo.cargo)])

        self.sit_pro_puesto = planificacion
        self.sp_par_presupuestaria = self.codigo_personal.codigo_distributivo.partida_codigo.codigo
        self.sp_rem_mensual = self.codigo_personal.codigo_distributivo.partida_codigo.rmu_sueldo

    def _vaciar_datos_pro(self):
        self.sit_pro_puesto = False
        self.sp_puesto = False
        self.sp_rem_mensual = False
        self.sp_par_presupuestaria = False
        self.sp_lugar_trabajo = False

    def _vaciar_datos_act(self):
        self.sit_act_puesto = False
        self.sa_lugar_trabajo = False
        self.sa_rem_mensual = False
        self.sa_par_presupuestaria = False

    @ api.onchange('tipo_seleccion2')
    def _des_tra2(self):
        sel = self.tipo_seleccion2
        if sel:
            self.tipo_seleccion1 = False
            self.tipo_seleccion3 = False
            self.tipo_seleccion4 = False
            self.otro = False
            self.seleccion = dict(
                self._fields['tipo_seleccion2'].selection).get(sel)
            if sel == 'cambio_administrativo':
                self._cargar_sa()
                self.sp_rem_mensual = self.sa_rem_mensual
            elif sel == 'intercambio':
                self._cargar_sa()
                self.sp_par_presupuestaria = self.sa_par_presupuestaria
            elif sel == "licencia":
                self._cargar_sa()
                self._vaciar_datos_pro()

    @ api.onchange('tipo_seleccion3')
    def _des_tra3(self):
        sel = self.tipo_seleccion3
        if sel:
            self.tipo_seleccion2 = False
            self.tipo_seleccion1 = False
            self.tipo_seleccion4 = False
            self.otro = False
            self.seleccion = dict(
                self._fields['tipo_seleccion3'].selection).get(sel)
            self._cargar_sa()
            if sel == 'reintegro':
                distributivo = self.env['ges.rrhh.distributivo'].search(
                    [('partida_codigo', '=', self.codigo_personal.partida_codigo.codigo)])

                planificacion = self.env['ges.rrhh.planificacion'].search(
                    [('nombre_cargo', '=', distributivo.cargo)])

                self.sp_puesto = planificacion
                self.sa_par_presupuestaria = self.codigo_personal.codigo_distributivo.partida_codigo.codigo
                self.sa_rem_mensual = self.codigo_personal.codigo_distributivo.partida_codigo.rmu_sueldo
            elif sel == 'revalorizacion':
                self._cargar_sa()
            elif sel == 'reclasificacion':
                self._cargar_sa()
            elif sel == 'renuncia':
                self._cargar_sa()
                self._vaciar_datos_pro()
                self.sa_par_presupuestaria = False

    @ api.onchange('tipo_seleccion4')
    def _des_tra4(self):
        if self.tipo_seleccion4:
            self.tipo_seleccion2 = False
            self.tipo_seleccion3 = False
            self.tipo_seleccion1 = False
            if not(self.tipo_seleccion4 == 'otro'):
                self.otro = False
            self.seleccion = dict(
                self._fields['tipo_seleccion4'].selection).get(self.tipo_seleccion4)
            self._cargar_sa()
            self._vaciar_datos_pro()

    @ api.onchange('sp_lugar_trabajo')
    def _oc_sp_lugar_trabajo(self):
        if self.sp_lugar_trabajo:
            sel = self.tipo_seleccion1
            if (sel == "subrogacion" or sel == "encargo" or sel == "ascenso") and self.sp_lugar_trabajo != self.sa_lugar_trabajo:
                self.sp_lugar_trabajo = False
                return self.notificar('Validación Lugar de Trabajo!', 'El Lugar de Trabajo debe ser el mismo')

    def _buscar_vacantes(self):
        personal = list(self.env['ges.rrhh.personal'].search([]))
        res = False
        for i in personal:
            if i.codigo_distributivo.partida_codigo.planificacion_codigo == self.sit_pro_puesto:
                res = i.codigo_empleado
        return res

    @ api.onchange('sit_pro_puesto')
    def _des_puesto_pro(self):
        if self.sit_pro_puesto:
            self.sp_puesto = self.sit_pro_puesto.nombre_cargo
            partida = self.env['ges.rrhh.partida'].search(
                [('planificacion_codigo', '=', self.sit_pro_puesto.id)])
            distributivo = self.env['ges.rrhh.distributivo'].search(
                [('partida_codigo.codigo', '=', partida.codigo)])
            if distributivo:
                self.sp_par_presupuestaria = str(
                    distributivo.partida_codigo.codigo)
                self.sp_rem_mensual = distributivo.partida_codigo.rmu_sueldo
            else:
                self._vaciar_datos_pro()
                return self.notificar('Validación Partidas!', 'Este puesto no tiene partidas')
            if self.tipo_seleccion1 == "ascenso":
                if self.sp_puesto == self.sa_puesto:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Ascenso!', 'Se vulneran los derechos -> No puede ascender al mismo puesto')
                if self.sa_proceso != self.sp_proceso:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Ascenso!', 'Se vulneran los derechos -> Cambio de proceso')
                if self.sp_rem_mensual <= self.sa_rem_mensual:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Ascenso!', 'Se vulneran los derechos -> El sueldo propuesto es menor o igual al actual')
            if self.tipo_seleccion1 == "subrogacion":
                if not(self._buscar_vacantes()):
                    self._vaciar_datos_pro()
                    self.tipo_seleccion1 = 'encargo'
                    return self.notificar('Validación Subrogación!',  'No se puede subrogar -> Cargo propuesto vacante -> Debe configurar un Encargo')
                else:
                    if self.sa_puesto == self.sp_puesto:
                        self._vaciar_datos_pro()
                        return self.notificar('Validación Subrogación!', 'No puede subrogar el mismo cargo')
                    if self.sa_proceso != self.sp_proceso:
                        self._vaciar_datos_pro()
                        return self.notificar('Validación Subrogación!', 'No se puede subrogar -> Procesos Diferentes')
                    if self.sp_rem_mensual < self.sa_rem_mensual:
                        self._vaciar_datos_pro()
                        return self.notificar('Validación Subrogación!', 'Se vulneran los derechos -> El sueldo propuesto es menor o igual al actual')
                    self.sp_puesto = str(self.sp_puesto)+(' (S)')
            if self.tipo_seleccion1 == "encargo":
                if self.sa_puesto == self.sp_puesto:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Encargo!',  'No se puede encargar el mismo cargo')
                if self.sa_proceso != self.sp_proceso:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Encargo!',  'No se puede encargar -> Procesos cambiados')
                if self.sa_subproceso != self.sp_subproceso:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Encargo!',  'No se puede encargar -> Subprocesos cambiados')
                if self.sp_rem_mensual < self.sa_rem_mensual:
                    self._vaciar_datos_pro()
                    return self.notificar('Validación Encargo!',  'Se vulneran los derechos -> El sueldo propuesto es menor o igual al actual')
                self.sp_puesto = str(self.sp_puesto)+(' (E)')
