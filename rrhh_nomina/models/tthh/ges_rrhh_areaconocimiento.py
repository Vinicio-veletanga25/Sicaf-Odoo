# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class AreaConocimiento(models.Model):
    _name = 'ges.rrhh.areaconocimiento'
    _description = 'Gestion RRHH - Área de Conocimiento'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Área', required=True, readonly=True)
    descripcion = fields.Char('Descripción Área', required=True)
    subarea_ids = fields.One2many(
        'ges.rrhh.subareaconocimiento', 'area_id', string="Subárea de Conocimiento")

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           str(record.descripcion)))
        return result


class SubareaConocimiento(models.Model):
    _name = 'ges.rrhh.subareaconocimiento'
    _description = 'Gestion RRHH - Subárea de Conocimiento'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Área', required=True, readonly=True,)
    descripcion = fields.Char('Descripción Área', required=True)
    area_id = fields.Many2one('ges.rrhh.areaconocimiento',
                              'Área de Conocimiento', readonly=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           str(record.descripcion)))
        return result
