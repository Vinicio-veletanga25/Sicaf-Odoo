# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class Motivo(models.Model):
    _name = 'ges.rrhh.motivo'
    _description = 'Gestion RRHH - Motivo'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    descripcion = fields.Char('Motivo', required=True,
                              help='Motivo del ingreso o salida')
    tipo = fields.Selection([('i', 'INGRESO'), ('s', 'SALIDA')], 'Tipo de Motivo', required=True,
                            help='Especifica el tipo de motivo; (I) si se trata de Ingreso y (S) si s e trata de Salida')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' '+record.descripcion))
        return result

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
