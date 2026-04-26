# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class DeclaracionBienes(models.Model):
    _name = 'ges.rrhh.declaracionbienes'
    _description = 'Gestion RRHH - Declaración de Bienes'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Dec. Bienes', required=True, default=lambda self: compute_default_codigo(
        self, 4), readonly=True, size=4)
    identificacion = fields.Selection([('inicio', 'INICIO DE GESTIÓN'), ('periodica', 'PERIODICA'), ('fin', 'FIN DE GESTIÓN')],
                                      'Id. de Declaración', required=True, help='Información Declaración de Bienes: Identificación de Declaración')
    fecha_declaracion = fields.Date('Fecha de Declaración de Bienes', required=True,
                                    help='Información Declaración de Bienes: Fecha de Declaración de Bienes')
    fecha_desde = fields.Date('Periodo Desde', required=True,
                              help='Información Declaración de Bienes: Fecha de Declaración de Bienes')
    fecha_hasta = fields.Date('Periodo Hasta',
                              help='Información Declaración de Bienes: Fecha de Declaración de Bienes')
    estado = fields.Selection([('activo', 'En servicio'), ('no_activo', 'Concluido')], 'Estado de Empleado', required=True,
                              help='Información Declaración de Bienes: Estado del empleado')
    cargo = fields.Many2one('ges.rrhh.cargo',
                            string='Puesto', required=True)
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Información Declaración de Bienes: Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
