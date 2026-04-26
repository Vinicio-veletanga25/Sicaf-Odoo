# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class EvaluacionDesempeno(models.Model):
    _name = 'ges.rrhh.evaluaciondesempeno'
    _description = 'Gestion RRHH - Evaluación de Desempeño'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, default=lambda self: compute_default_codigo(
        self, 4), readonly=True, size=4)
    periodo_desde = fields.Date('Periodo Desde', required=True,
                                help='Información de Evaluación de Desempeño: Fecha Desde')
    periodo_hasta = fields.Date('Período Hasta', required=True,
                                help='Información de Evaluación de Desempeño: Fecha Hasta')
    puntaje = fields.Float('Puntaje', required=True,
                           help='Información de Evaluación de Desempeño: Unidad administrativa')
    calificacion = fields.Float('Calificación', required=True,
                                help='Información de Evaluación de Desempeño: Calificacion')
    observaciones = fields.Text(
        'Observaciones', required=True, help='Información de Evaluación de Desempeño')
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)