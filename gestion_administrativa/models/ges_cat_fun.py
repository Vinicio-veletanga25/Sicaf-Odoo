# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
class Organismo(models.Model):
    _name = 'ges.cat.fun.organismo'
    _description = 'Gestion -  Catologo - Funcional - Organismo '
    _rec_name = 'codigo'
    codigo_organismo = fields.Char('Código del Organismo', required=True, size=3, help='Código del Organismo')
    descripcion_organismo = fields.Text('Descripción del Organismo', required=True, help='Descripción del Organismo')
    codigo_correlativa = fields.Char('Codigo Correlativo', required=True, help='Código Correlativo')
    descripcion_correlativa = fields.Text('Descripción correlativa', help='Descripción Correlativa')
    codigo = fields.Char('Codigo', compute='obtener_codigo', readonly=True, store=True, help='Codigo')

    @api.depends('codigo_organismo', 'codigo_correlativa')
    def obtener_codigo(self):
        self.codigo = str(self.codigo_organismo)+ '' + str(self.codigo_correlativa)
        return True

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo_organismo + ' ' + record.descripcion_organismo + ' - ' + record.codigo_correlativa + ' ' + record.descripcion_correlativa))
        return result

class Fuente(models.Model):
    _name = 'ges.cat.fun.fuente'
    _description = 'Gestion -  Catologo - Funcional - Fuente '
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=3, help='Codigo del Fuente')
    descripcion = fields.Char('Descripción', required=True, help='Descripción del Fuente')
    tipo_id = fields.Many2one('ges.cat.fun.tipo', string='Tipo', required=True, help='Tipo de Cuenta/Item')
    fuente_padre_id = fields.Many2one('ges.cat.fun.fuente', string='Fuente Padre', help='Fuente Padre')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class Tipo(models.Model):
    _name = 'ges.cat.fun.tipo'
    _description = 'Gestion -  Catologo - Fuente - Tipo'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=1, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result
