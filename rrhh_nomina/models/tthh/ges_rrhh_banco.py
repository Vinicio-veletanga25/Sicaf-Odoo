# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models

class EntidadFinanciera(models.Model):
    _name = 'ges.rrhh.entidadfinanciera'
    _description = 'Gestion RRHH - Entidad Financiera'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    nombre = fields.Char('Nombre', required=True)
    descripcion = fields.Char('Descripción')

    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.nombre))
        return result

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)