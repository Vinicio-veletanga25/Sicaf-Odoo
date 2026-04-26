# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class FacturaCabecera(models.Model):
    _name = 'fel.facturacabecera'
    #_rec_name = ''
    currency_id = fields.Many2one('res.currency', "Currency")
    cedula = fields.Char('Cédula', required=True)
    nombre = fields.Char('Nombre', required=True, size=50)
    fecha = fields.Date('Fecha', required=True)
    total = fields.Float('Total')
    detalle_ids = fields.One2many('fel.facturadetalle', 'facturacabecera_id', string='Detalles')
    iva = fields.Monetary('Iva', required=True, default=0.0)
    subtotal = fields.Monetary('Subtotal', required=True, default=0.0)

    @api.onchange('detalle_ids', 'detalle_ids.subtotal' )
    def _onchange_subtotal(self):
        self.subtotal = sum([detalle.subtotal for detalle in self.detalle_ids])
        self.iva = self.subtotal * 0.12
        self.total = self.subtotal + self.iva

    #@api.onc
                
class FacturaDetalle(models.Model):
    _name = 'fel.facturadetalle'
    _description = '(NULL)'
    #_rec_name = ''
    currency_id = fields.Many2one('res.currency', "Currency")
    cantidad = fields.Integer('Cantidad', default=1)
    subtotal = fields.Float('Subtotal', compute='_calcular_subtotal', store=True)
    facturacabecera_id = fields.Many2one('fel.facturacabecera', string='Factura', required=True)
    producto_id = fields.Many2one('fel.productos', string='Producto', required=True)
    valor = fields.Monetary(related='producto_id.valor', store=False, readonly=True, string="Valor")
    

    @api.depends('cantidad')
    def _calcular_subtotal(self):
        for record in self:
            record.subtotal = record.cantidad * record.valor
    
    @api.constrains('cantidad')
    def _check_stock(self):
        for record in self:
            if (record.cantidad > record.producto_id.stock):
                raise ValidationError('No tenemos stock suficiente ' + str(record.producto_id.descripcion))
    
    @api.model
    def create(self, values):
        res = super(FacturaDetalle, self).create(values)
        id_producto = values['producto_id']
        producto = self.env['fel.productos'].search([['id','=',int(id_producto)]])
        cantidadNueva = producto.stock - int(values['cantidad'])
        producto.write({'stock':cantidadNueva})
        return res

class Productos(models.Model):
    _name = 'fel.productos'
    _description = '(NULL)'
    _rec_name = 'codigo'
    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', required=True)
    descripcion = fields.Char('Descripción', required=True)
    valor = fields.Monetary('Valor', required=True, default=0.0)
    stock = fields.Float('Stock', required=True)
    estado = fields.Boolean('Estado', default=True)

    def name_get(self):
        result = [] 
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result



