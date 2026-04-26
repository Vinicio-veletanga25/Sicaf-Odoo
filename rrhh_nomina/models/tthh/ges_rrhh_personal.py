# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models

class Personal(models.Model):
    _name = 'ges.rrhh.personal'
    _description = 'Gestion RRHH - Personal'
    _rec_name = 'codigo_empleado'
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    codigo_distributivo = fields.Many2one(
        'ges.rrhh.distributivo', string='Cargo', required=True, ondelete="cascade")
    partida = fields.Char(related='codigo_distributivo.partida_codigo.codigo',
                          string='Partida', stored=False, readonly=True)
    regimen_laboral = fields.Selection(
        related='codigo_distributivo.regimen_laboral', stored=False, readonly=True)
    nivel = fields.Char(
        related='codigo_distributivo.nivel', stored=False, readonly=True)
    rmu_sueldo = fields.Float(
        related='codigo_distributivo.partida_codigo.rmu_sueldo', stored=False, readonly=True)
    codigo_empleado = fields.Many2one('ges.rrhh.empleado', string='Empleado', required=False)
    educacion = fields.Char(
        related='codigo_empleado.numero_identificacion', required=False)
    estado = fields.Char("Estado", required=False,
                         store=False, default=lambda self: "VACANTE")

    def name_get(self):
        result = []
        for record in self:
            if record.codigo_empleado:
                result.append((record.id, record.codigo+' '+str(
                    record.codigo_empleado.nombres+' '+str(record.codigo_empleado.apellidos))))
            else:
                result.append((record.id, record.codigo))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
