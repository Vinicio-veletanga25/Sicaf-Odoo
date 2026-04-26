# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class Pais(models.Model):
    _name = 'ges.cat.geo.pais'
    _description = 'Gestion -  Catologo - Geografica - Pais'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result
    
class Region(models.Model):
    _name = 'ges.cat.geo.region'
    _description = 'Gestion -  Catologo - Geografica - Region '
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    pais_id = fields.Many2one('ges.cat.geo.pais', string='Pais', help='Pais')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class Provincia(models.Model):
    _name = 'ges.cat.geo.provincia'
    _description = 'Gestion - Catologo -  Geografica -  Provincia'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo de la Provincia')
    descripcion = fields.Char('Descripción', required=True, help='Descripción de la Provincia')
    region_id = fields.Many2one('ges.cat.geo.region', string='Region', required=True, help='Region')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class Canton(models.Model):
    _name = 'ges.cat.geo.canton'
    _description = 'Gestion - Catologo -  Geografica -  Canton'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    provincia_id = fields.Many2one('ges.cat.geo.provincia', string='Provincia', required=True, help='Provincia')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class Parroquia(models.Model):
    _name = 'ges.cat.geo.parroquia'
    _description = 'Gestion - Catologo - Geografica - Parroquia'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    canton_id = fields.Many2one('ges.cat.geo.canton', string='Canton', required=True, help='Canton')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result
