# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from datetime import datetime
from lxml import etree
from odoo.exceptions import ValidationError
import json
import re

class Proveedor(models.Model):
    _name = 'prv.proveedor'
    _description = 'Proveedor - Compras'
    _rec_name = 'ruc'

    ruc = fields.Char('Ruc', required=True, size=13, help='Ruc o Cedula')
    razon_social = fields.Char('Razón Social', required=True)
    clase_contribuyente = fields.Selection([('Persona Natural', 'Persona Natural'), ('Sociedad', 'Sociedad')], string='Clase de Contrubuyente', default='Persona Natural')
    obligado_contabilidad = fields.Boolean('Obligado a llevar contabilidad', default=True)
    calificacion_artesanal = fields.Boolean('Calificación Artesanal', default=False)
    actividad_economica = fields.Char('Actividad Economica')
    canton_id = fields.Many2one('ges.cat.geo.canton', required=True)
    provincia_id = fields.Many2one(related='canton_id.provincia_id', store=False, readonly=False, required=True)
    region_id = fields.Many2one(related='provincia_id.region_id', store=False, readonly=False, required=True)
    telefono = fields.Char('Telefono', required=True)
    direccion = fields.Char('Dirección del establecimiento', required=True)
    correo_electronico = fields.Char('Correo Electrónico', required=True)
    estado = fields.Boolean('Estado', default=True)

    @api.onchange('clase_contribuyente')
    def _onchange_clase_contribuyente(self):
        if(self.clase_contribuyente == 'Sociedad'):
            self.obligado_contabilidad = True
    @api.onchange('ruc')
    def _onchange_ruc(self):
        if self.ruc:
            if re.match("^[0-9]{13}$", self.ruc) == None:
                raise ValidationError("Ingresa un Ruc de 13 caracteres numericos")
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.ruc) + ' ' + str(record.razon_social)))
        return result


class ProveedorOrden(models.Model):
    _name = 'prv.proveedororden'
    _description = 'Compras - Proveedor Orden Compra'
    _rec_name = 'proveedor_id'
    currency_id = fields.Many2one('res.currency', "Currency")
    orden_id = fields.Many2one('com.orden', string='Orden', required=True, help='Orden', ondelete='cascade')
    proveedor_id = fields.Many2one('prv.proveedor', string='Proveedor', help='Proveedor', copy=False, ondelete='cascade')
    fecha_entrega = fields.Date('Fecha de Entrega de cotización', required=True, default=fields.Date.today, help='Fecha de entrega', copy=False)
    ganador = fields.Boolean('Ganador', readonly=True, default=False, help='Ganador por intima cuantia', copy=False)
    anticipo = fields.Boolean('Anticipo', default=False, help='Anticipo de pago para el Proveedor', copy=False)
    notas = fields.Text('Notas', help='Notas adicionales del Proveedor', copy=False)
    calidad = fields.Selection([('Alta', 'Alta'), ('Media', 'Media'), ('Baja', 'Baja')], string='Calidad', default='Baja', help='Calidad del producto', copy=False)
    ponderacion = fields.Integer('Ponderacion', default=0, compute='calcular_ponderacion', store=True, help='Ponderacion del Proveedor', copy=False)
    proveedor_orden_detalle_ids = fields.One2many('prv.proveedorordendetalle', 'proveedor_orden_id', string='Proveedor Detalle', help='Lista de Productos del Proveedor', copy=True, ondelete='cascade', required=True)
    total = fields.Monetary('Total', default=0.0, compute='calcular_total', store=True, help='Total', copy=False)
    subtotal_cero = fields.Monetary('SubTotal 0%', default=0.0, store=True, help='SubTotal 0%', copy=False)
    subtotal_impuesto = fields.Monetary('SubTotal 12%', default=0.0, store=True, help='SubTotal Impuesto 12%', copy=False)
    iva = fields.Monetary('Iva', default=0.0, store=True, copy=False)
    segundo = fields.Boolean(string='segundo', store=False, default=False, copy=False)
    tipo_producto_ids = fields.Many2many('prd.tipoproducto', string="Tipo de compra", store=False, copy=False, required=False)
    
    @api.depends('calidad', 'anticipo')
    def calcular_ponderacion(self):
        for record in self:
            if record.anticipo == True:
                record.ponderacion = -1
            else:
                if record.calidad == 'Baja':
                    record.ponderacion = 1
                elif record.calidad == 'Media':
                    record.ponderacion = 2
                else:
                    record.ponderacion = 3
                fecha = record.fecha_entrega
                if fecha.day < 16 :
                    record.ponderacion = record.ponderacion + 3
                elif fecha.day < 31:
                    record.ponderacion = record.ponderacion + 2
                else:
                    record.ponderacion = record.ponderacion + 1
        return True

    @api.depends('proveedor_orden_detalle_ids', 'proveedor_orden_detalle_ids.valor_total')
    def calcular_total(self):
        for record in self:
            if record.proveedor_orden_detalle_ids:
                record.subtotal_impuesto = sum(
                    [proveedor_orden_detalle.valor_total for proveedor_orden_detalle in record.proveedor_orden_detalle_ids if proveedor_orden_detalle.iva_id.valor == 0.12])
                record.subtotal_cero = sum(
                    [proveedor_orden_detalle.valor_total for proveedor_orden_detalle in record.proveedor_orden_detalle_ids if proveedor_orden_detalle.iva_id.valor == 0.0])
                record.iva = record.subtotal_impuesto * 0.12
                record.total = record.subtotal_cero + record.subtotal_impuesto + record.iva
        return record.total
    @api.constrains('proveedor_orden_detalle_ids')
    def _check_proveedor_orden_detalle_ids(self):
        for record in self:
            list_producto = [proveedor_orden_detalle.producto_id.id for proveedor_orden_detalle in record.proveedor_orden_detalle_ids]
            if(len(list_producto) != len(set(list_producto))):
                raise ValidationError('Existe duplicación de productos dentro de la cotización.')

class ProveedorOrdenDetalle(models.Model):
    _name = 'prv.proveedorordendetalle'
    _description = 'Compras - Proveedor Orden Compra Detalle'
    #_rec_name = ''

    @api.model
    def _default_iva_id(self):
        return self.env['prd.iva'].search([('descripcion', '=', '12 %')], limit=1)
    
    currency_id = fields.Many2one('res.currency', "Currency")
    producto_id = fields.Many2one('prd.producto', string='Producto', help='Producto', ondelete='cascade')
    cantidad = fields.Integer('Cantidad',default=1, required=True, help='Cantidad del Producto')
    valor_unitario = fields.Monetary('Valor Unitario', default=0.0, help='Valor Unitario', copy=False)
    iva_id = fields.Many2one('prd.iva', string='Iva', required=True, help='Iva', default=_default_iva_id, copy=False)
    valor_total = fields.Monetary('Valor Total', default=0.0, compute='calcular_valor_total', store=True, help='Valor Total', copy=False)
    proveedor_orden_id = fields.Many2one('prv.proveedororden', string='Proveedor', required=True, help='Proveedor Orden', ondelete='cascade')

    @api.model
    def fields_view_get(self, view_id=None, view_type='tree', toolbar=False, submenu=False):
        res = super(ProveedorOrdenDetalle, self).fields_view_get(view_id=view_id,view_type=view_type,toolbar=toolbar,submenu=submenu)
        default_type = self.env.context.get('default_segundo', False)
        if (default_type):
            doc = etree.XML(res['arch'])
            for t in doc.xpath("//"+view_type):
                t.attrib['create'] = '0'
            res['arch'] = etree.tostring(doc)
        return res

    @api.depends('cantidad', 'valor_unitario')
    def calcular_valor_total(self):
        for record in self:
            record.valor_total = record.cantidad * record.valor_unitario
        return True
    