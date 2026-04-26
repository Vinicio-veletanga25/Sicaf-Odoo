from odoo import api, exceptions
from ...models.tthh import ges_rrhh_distributivo


class DistributivoController(ges_rrhh_distributivo.Distributivo):

    @api.onchange('partida_codigo')
    def _compute_rmu_sueldo(self):
        if self.partida_codigo:
            if self.njs:
                self.nivel = self.njs
            if self.sp:
                self.nivel = self.sp
            if self.spa:
                self.nivel = self.spa
            if self.sps:
                self.nivel = self.sps

    @api.onchange('partida_codigo')
    def _calculo_bonos(self):
        if self.partida_codigo:
            self.decimo_tercero = self.rmu_anual / 12
            self.decimo_cuarto = 400
            self.fondo_reserva = self.rmu_anual * 0.833
            self.aporte_patronal = self.rmu_anual * 0.915
            self.aporte_personal = self.rmu_anual * 0.01
            self.vacaciones = (self.rmu_anual / 30) * 5

    @api.onchange('regimen_laboral')
    def _recalcular_bonos(self):
        print(self.regimen_laboral)

    @api.onchange('partida_codigo')
    def _filtrado_partidas(self):
        partidas = self.env['ges.rrhh.partida'].search([]).mapped('codigo')
        distributivos = self.env['ges.rrhh.distributivo'].search(
            []).mapped('partida_codigo.codigo')
        domain = [('codigo', 'in', list(set(partidas)-set(distributivos)))]
        return {'domain': {'partida_codigo': domain}}
