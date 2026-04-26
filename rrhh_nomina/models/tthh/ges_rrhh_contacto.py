# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class Contacto(models.Model):
    _name = 'ges.rrhh.contacto'
    _description = 'Gestion RRHH - Contacto'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), help='Contacto de Emergencia')
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Empleado', required=True, help='Contacto de Emergencia')
    apellidos = fields.Char('Apellidos', help='Contacto de Emergencia')
    nombres = fields.Char('Nombres', help='Contacto de Emergencia')
    parentesco = fields.Char('Parentesco', help='Contacto de Emergencia')
    telefono_convencional = fields.Char(
        'Teléfono Convencional', help='Contacto de Emergencia')
    telefono_celular = fields.Char(
        'Teléfono celular', help='Contacto de Emergencia')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           record.apellidos+''+record.nombres))
        return result

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
