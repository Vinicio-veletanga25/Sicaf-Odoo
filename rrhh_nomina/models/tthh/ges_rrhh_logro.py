# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class Logro(models.Model):
    _name = 'ges.rrhh.logro'
    _description = 'Gestion RRHH - Logros'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Logro', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    tipo = fields.Selection([('academicos', 'ACADEMICOS'), ('laborales', 'LABORALES'), ('artisticos', 'ARTISTICOS'), ('deportivos', 'DEPORTIVOS')],
                            'Tipo de Logro', required=True, help='Información Logros: Tipo de Logro del Empleado')
    descripcion = fields.Text('Descripción Logro', required=True)
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           str(record.descripcion)))
        return result
