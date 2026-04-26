# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
class Ambito(models.Model):
    _name = 'ges.cat.cen.ambito'
    _description = 'Gestion -  Catologo - Centro Gestor - Ambito'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4)
    descripcion = fields.Char('Descripción', required=True)
    detalle = fields.Char('Detalle', required=True, help='Detalle del Ambito')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class UDAF(models.Model):
    _name = 'ges.cat.cen.udaf'
    _description = 'Gestion -  Catologo - Centro Gestor - UDAF'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    ambito_id = fields.Many2one('ges.cat.cen.ambito', string='Ambito', required=True, help='Ambito')
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class UnidadCordinadora(models.Model):
    _name = 'ges.cat.cen.unidadcordinadora'
    _description = 'Gestion -  Catologo - Centro Gestor - Unidad Cordinadora'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    udaf_id = fields.Many2one('ges.cat.cen.udaf', string='UDAF', required=True, help='UDAF')
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class UnidadGestion(models.Model):
    _name = 'ges.cat.cen.unidadgestion'
    _description = 'Gestion -  Catologo - Centro Gestor -  Unidad Gestion'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    unidad_cordinadora_id = fields.Many2one('ges.cat.cen.unidadcordinadora', string='Unidad Cordinadoral', required=True, help='Unidad Cordinadora')
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class UnidadOperativa(models.Model):
    _name = 'ges.cat.cen.unidadoperativa'
    _description = 'Gestion -  Catologo - Centro Gestor -  UnidadOperativa'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    unidad_gestion_id = fields.Many2one('ges.cat.cen.unidadgestion', string='Unidad Gestión', required=True, help='Unidad Gestión')
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


