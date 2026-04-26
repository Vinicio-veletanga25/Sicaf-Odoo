from odoo import api, exceptions
from ...models.tthh import ges_rrhh_partida


class PartidaController(ges_rrhh_partida.Partida):
    @api.onchange('rmu_sueldo')
    def _validar_rmu_sueldo(self):
        texto = 'Solo puede asignar un sueldo dentro del rango: {0} - {1}'
        return texto
        if self.rmu_sueldo:
            if self.rmu_njs and (self.rmu_sueldo < self.rmu_njs_min or self.rmu_sueldo > self.rmu_njs):
                raise exceptions.Warning(
                    texto.format(self.rmu_njs_min, self.rmu_njs))
            if self.rmu_sp and (self.rmu_sueldo < self.rmu_sp_min or self.rmu_sueldo > self.rmu_sp):
                raise exceptions.Warning(
                    texto.format(self.rmu_sp_min, self.rmu_sp))
            if self.rmu_spa and (self.rmu_sueldo < self.rmu_spa_min or self.rmu_sueldo > self.rmu_spa):
                raise exceptions.Warning(
                    texto.format(self.rmu_spa_min, self.rmu_spa))
            if self.rmu_sps and (self.rmu_sueldo < self.rmu_sps_min or self.rmu_sueldo > self.rmu_sps):
                raise exceptions.Warning(
                    texto.format(self.rmu_sps_min, self.rmu_sps))

    @api.onchange('presupuesto_id')
    def cambiar_historial(self):
        if self.certificado_id:
            self.historial_presupuesto = self.presupuesto_id.valor-self.rmu_sueldo_anual

    @api.onchange('rmu_sueldo')
    def _compute_rmu_sueldo_anual(self):
        if self.rmu_sueldo:
            self.rmu_sueldo_anual = self.rmu_sueldo * 12

    def _select_item(self):
        if self.planificacion_codigo.servidor_carrera or self.rmu_njs:
            self.nominal = self._compute_default_nominal()

    # @api.onchange('planificacion_codigo')
    # def _item_presupuestario(self):
    #     certificados = []
    #     domain = []
    #     item = ''
    #     if self.planificacion_codigo:
    #         if self.rmu_njs or self.servidor:
    #             item = '51.01.05'
    #         if self.rmu_sps:
    #             item = '51.01.06'
    #         if not(self.servidor) and (self.rmu_sp or self.rmu_spa):
    #             item = '51.05.10'
    #         certificados = self.env['pre.certificado'].search(
    #             [('presupuesto_id.item_id.codigo', 'like', '%{0}%'.format(item))]).mapped('id')
    #     domain.append(('id', 'in', certificados))
    #     return {'domain': {'certificado_id': domain}}