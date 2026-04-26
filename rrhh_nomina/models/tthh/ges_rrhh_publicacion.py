# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class Publicacion(models.Model):
    _name = 'ges.rrhh.publicacion'
    _description = 'Gestion RRHH - Publicaciones'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Publicación', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    tipo = fields.Selection([('articulos', 'ARTICULOS'), ('libros', 'LIBROS'), ('ponencias', 'PONENCIAS'), ('otros', 'OTROS')],
                            'Tipo de Publicación', required=True, help='Información Planificación: Tipo de Planificación del Empleado')
    descripcion = fields.Text('Descripción Publicación', required=True)
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           str(record.descripcion)))
        return result
