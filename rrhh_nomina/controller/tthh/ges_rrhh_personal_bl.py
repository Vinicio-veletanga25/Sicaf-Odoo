from ...models.tthh import ges_rrhh_personal
from odoo import api, exceptions

class PersonalController(ges_rrhh_personal.Personal):

    @api.onchange('codigo_distributivo')
    def _filtrado_partidas(self):
        partidas = self.env['ges.rrhh.distributivo'].search(
            []).mapped('codigo')
        personal = self.env['ges.rrhh.personal'].search(
            []).mapped('codigo_distributivo.codigo')
        domain = [('codigo', 'in', list(set(partidas)-set(personal)))]
        empleados = self.env['ges.rrhh.empleado'].search(
            [('puesto_institucional', '=', self.codigo_distributivo.partida_codigo.planificacion_codigo.id)]).mapped('codigo')
        domain2 = [('codigo', 'in',list(empleados))]
        return {'domain': {'codigo_distributivo': domain, 'codigo_empleado': domain2}}

    @api.onchange('codigo_empleado')
    def _filtrado_empleados(self):
        if self.codigo_empleado.regimen_laboral != self.codigo_distributivo.regimen_laboral:
            self.codigo_empleado = False
            mess = {
                'title': 'Validación Regimen de Trabajo!',
                'type': 'notification',
                'message': 'Regimen de Trabajo Diferente'
            }
            return {'warning': mess}
