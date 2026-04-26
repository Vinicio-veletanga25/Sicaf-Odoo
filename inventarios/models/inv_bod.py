# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models, exceptions


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0')+1)
    return numero.zfill(tam)


class CentroGestor(models.Model):
    _name = 'inv.bod.centrogestor'
    _rec_name = ''
    codigo = fields.Char('Nominal', required=True, size=3, readonly=True,
                         default=lambda self: compute_default_codigo(self, 3), help='Nominal')
    noBodega = fields.Char('NumeroBodega', required=True,
                           help='Numero de Bodega')
    tipo = fields.Selection([('fisica', 'FISICA'), ('virtual', 'VIRTUAL')],
                            'TIPO DE BODEGA', default='fisica', required=True, help='TIPO DE BODEGA')
    naturaleza = fields.Selection([('administracion', 'ADMINISTRACIÓN'), ('inversion', 'INVERSIÓN'), (
        'produccion', 'PRODUCCIÓN')], 'NATURALEZA', default='administracion', required=True, help='NATURALEZA')
    Denominacion = fields.Char(
        'Denominacion', required=True, help='Denominacion')
    uni_operativa_id = fields.Many2one(
        'pre.centrogestor', string='Centro Gestor', required=True, help='Centro Gestor')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo +
                           ' ' + record.Denominacion))
        return result

    @api.onchange('uni_operativa_id')
    def _get_code(self):
        centrogestor = self.uni_operativa_id
        codigo = ''
        if centrogestor:
            codigo = centrogestor.codigo + self.codigo
        self.noBodega = codigo

    @api.onchange('Denominacion')
    def _description_mayusculas(self):
        if self.Denominacion:
            self.Denominacion = str(self.Denominacion).upper()