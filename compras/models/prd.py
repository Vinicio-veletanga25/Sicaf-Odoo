# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)

class Producto(models.Model):
    _name = 'prd.producto'
    _description = 'Producto - Producto'
    _rec_name = 'descripcion'

    codigo = fields.Char('Código', required=True, help='Código del producto', default=lambda self: compute_default_codigo(self,5))
    estado = fields.Boolean('Estado', default=True, help='Estado')
    descripcion = fields.Char('Descripción', help='Descripción del Producto')
    caducidad = fields.Boolean('Caducidad', default=False, help='Caducidad')
    lote = fields.Boolean('Lote', default=False, help='Lote')
    cantidad = fields.Integer('Cantidad', default=1, help='Cantidad / Stock del Producto')
    iva_id = fields.Many2one('prd.iva', string='Iva', help='Iva' 'valor_unitario', default=1)
    unidad_medida_id = fields.Many2one('prd.unidadmedida', string='Unidad de Medida', help='Unidad de Medida', default=1000)
    tipo_producto_id = fields.Many2one('prd.tipoproducto', string='Tipo de Producto', help='Tipo de Producto', default=4)
    producto_item_ids = fields.Many2many(comodel_name='ges.cat.cue.item', string='Items Presupuestarios', relation='prd_producto_item', help='Items Presupuestarios validacion')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Iva(models.Model):
    _name = 'prd.iva'
    _description = 'Producto - Iva Producto'
    _rec_name = 'descripcion'
    descripcion = fields.Char('Descripción', required=True, help='Descripción del Iva')
    valor = fields.Float('Porcentaje', required=True, digits=(12,2), default=0.0, help='Valor en porcentaje del Iva')
    estado = fields.Boolean('Estado', default=True, help='Estado')


class UnidadMedida(models.Model):
    _name = 'prd.unidadmedida'
    _description = 'Producto - Unidad Medida'
    _rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código Unidad Medida')
    descripcion = fields.Char('Descripción', required=True, help='Descripción del Iva')
    estado = fields.Boolean('Estado', default=True, help='Estado')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class TipoProducto(models.Model):
    _name = 'prd.tipoproducto'
    _description = 'Producto - Tipo Producto'
    _rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código del tipo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción del Iva')
    estado = fields.Boolean('Estado', default=True, help='Estado')



