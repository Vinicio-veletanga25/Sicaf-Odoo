from ...models.tthh import ges_rrhh_empleado
from odoo import api, exceptions
from datetime import date


class EmpleadoController(ges_rrhh_empleado.Empleado):

    @api.onchange('fecha_nacimiento')
    def _calcular_edad(self):
        if self.fecha_nacimiento:
            fecha_actual = date.today()
            self.edad = fecha_actual.year - self.fecha_nacimiento.year - \
                ((fecha_actual.month, fecha_actual.day) <
                 (self.fecha_nacimiento.month, self.fecha_nacimiento.day))

    @api.onchange('numero_identificacion')
    def _validar_cedula_empleado(self):
        if self.tipo_identificacion and self.tipo_identificacion == "cedula":
            if(self.numero_identificacion):
                if(self._validar_cedula(self.numero_identificacion) != True):
                    raise exceptions.Warning('NÚMERO DE CEDULA INCORRECTO')

    @api.onchange('numero_identificacion_conyuge')
    def _validar_cedula_conyuge(self):
        if self.tipo_identificacion_conyuge and self.tipo_identificacion == "cedula":
            if(self.numero_identificacion_conyuge):
                if(self._validar_cedula(self.numero_identificacion_conyuge) != True):
                    raise exceptions.Warning(
                        'NÚMERO DE CEDULA DEL CONYUGE INCORRECTO')

    def _validar_cedula(self, cedula):
        numPar = 0
        numImpar = 0
        aux = 0
        for i in range(0, len(cedula) - 1):
            if i % 2 == 0:
                aux = int(cedula[i]) * 2
                if aux >= 10:
                    aux -= 9
                numPar += aux
            else:
                numImpar += int(cedula[i])
        suma = numPar + numImpar
        residuo = suma % 10
        if residuo != 0:
            residuo = 10 - residuo
        if residuo == int(cedula[len(cedula) - 1]):
            return True
        return False

    @api.onchange('puesto_institucional')
    def _compute_puesto_institucional(self):
        if self.puesto_institucional.planificacion_codigo:
            if self.puesto_institucional.planificacion_codigo.njs_codigo:
                self.grupo_ocupacional = self.puesto_institucional.planificacion_codigo.njs_codigo.codigo
            elif self.puesto_institucional.planificacion_codigo.sp_codigo:
                self.grupo_ocupacional = self.puesto_institucional.planificacion_codigo.sp_codigo.codigo
            elif self.puesto_institucional.planificacion_codigo.spa_codigo:
                self.grupo_ocupacional = self.puesto_institucional.planificacion_codigo.spa_codigo.codigo
            elif self.puesto_institucional.planificacion_codigo.sps_codigo:
                self.grupo_ocupacional = self.puesto_institucional.planificacion_codigo.sps_codigo.codigo

    @api.onchange('pais_residencia')
    def _filtrado_provincias(self):
        provincias = self.env['ges.cat.geo.provincia'].search(
            [('region_id.pais_id.id', '=', self.pais_residencia.id)]).mapped('id')

        self.provincia_residencia = False
        self.canton_residencia = False
        self.parroquia_residencia = False
        domain = [('id', 'in', provincias)]
        return {'domain': {'provincia_residencia': domain}}

    @api.onchange('provincia_residencia')
    def _filtrado_cantones(self):
        cantones = self.env['ges.cat.geo.canton'].search(
            [('provincia_id.id', '=', self.provincia_residencia.id)]).mapped('id')
        self.canton_residencia = False
        self.parroquia_residencia = False
        domain = [('id', 'in', cantones)]
        return {'domain': {'canton_residencia': domain}}

    @api.onchange('canton_residencia')
    def _filtrado_parroquias(self):
        parroquias = self.env['ges.cat.geo.parroquia'].search(
            [('canton_id.id', '=', self.canton_residencia.id)]).mapped('id')
        self.parroquia_residencia = False
        domain = [('id', 'in', parroquias)]
        return {'domain': {'parroquia_residencia': domain}}

    @api.onchange('provincia_bien')
    def _filtrado_cantones_bien(self):
        cantones = self.env['ges.cat.geo.canton'].search(
            [('provincia_id.id', '=', self.provincia_bien.id)]).mapped('id')
        self.canton_bien = False
        domain = [('id', 'in', cantones)]
        return {'domain': {'canton_bien': domain}}

    @api.onchange('regimen_laboral')
    def _validar_rl(self):
        self.modalidad_laboral = False

    @api.onchange('modalidad_laboral')
    def _validar_ml(self):
        sel = self.modalidad_laboral
        mess = {
            'title': 'Validación Regimen Laboral!',
            'message': 'Esta modalidad no pertenece al Regimen Laboral seleccionado'
        }
        if self.regimen_laboral and self.regimen_laboral == 'losep' and (sel == 'colectivo' or sel == 'indefinido' or sel == 'fijo' or sel == 'eventual'):
            self.modalidad_laboral = False
            return {'warning': mess}
        if self.regimen_laboral and self.regimen_laboral == 'codigo_trabajo' and (sel == 'ocasional' or sel == 'provisional' or sel == 'regular' or sel == 'plazo_fijo' or sel == 'eleccion_popular' or sel == 'libre_remocion'):
            self.modalidad_laboral = False
            return {'warning': mess}
