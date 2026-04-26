# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class NacionalidadIndigena(models.Model):
    _name = 'ges.rrhh.nacionalidadindigena'
    _description = 'Gestion RRHH - Nacionalidad Indígena'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    descripcion = fields.Char('Descripción', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' '+record.descripcion))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
