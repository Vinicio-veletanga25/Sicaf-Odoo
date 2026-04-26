# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
from odoo import api, fields, models
from odoo.exceptions import ValidationError, UserError
import json

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)

class Orden(models.Model):
    _name = 'com.orden'
    _description = 'Compras - Orden'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Código', default=lambda self: compute_default_codigo(self,3), readonly=True)
    descripcion = fields.Text('Descripción', help='Descripción', required=True, default='')
    fecha = fields.Date('Fecha de Orden', required=True, default=fields.Date.today, help='Fecha de Orden')
    tipo_producto_ids = fields.Many2many('prd.tipoproducto', string="Tipo de compra", required=True, ondelete='cascade')
    nota = fields.Text('Notas', help='NotMany2manyas de la Orden')
    state = fields.Selection([('Solicitado', 'Solicitado'),  ('Consolidado', 'Consolidado'), ('Comprometido', 'Comprometido'), ('Pagado', 'Pagado')], default='Solicitado', help='Estado de la Orden de Compra', required=True)
    certificacion_id = fields.Many2one('pre.certificacion', string='Certificado', ondelete='cascade', required=True)
    certificado_ids = fields.One2many('com.certificadoorden', 'orden_id', string='Certificados', required=True)
    etapas = fields.Selection([('Informe', 'Informe de necesidad'), ('Tdrs', 'TDRs'), ('Aprobacion', 'Aprobación de TDRs'), ('Certificado', 'Certificado'), ('Comparativo', 'Cuadro Comparativo'), ('SolicitudPAP', 'Solicitud PAP'), ('CertificacionPAP', 'Certificación PAP'), ('SolicitudCATE', 'Solicitud CATE'), ('CertificacionCATE', 'Certificación CATE'), ('SolicitudCP', 'Solicitud CP'), ('CertificacionCP', 'Certificación CP'), ('Contratacion', ' Objeto de Contratacion'), ('Orden', 'Emision de Orden')], help='Estado del proceso de orden')
    informe = fields.Binary('Informe', attachment=True, help='Informe')
    tdrs = fields.Binary('TDRs o Especificaciones Técnicas', attachment=True, help='TDRs o Especificaciones Técnicas')
    aprobacion = fields.Binary('Aprobación de TDRs o Especificaciones Técnicas', attachment=True,
                               help='Aprobación de TDRs o Especificaciones Técnicas')
    certificado = fields.Binary('Certificado', attachment=True, help='Certificado')
    solicitud_pap = fields.Binary('Solicitud de Certificación PAP', attachment=True,
                                  help='Solicitud de Certificación PAP')
    certificado_pap = fields.Binary('Certificación PAP', attachment=True, help='Certificación PAP')
    solicitud_cate = fields.Binary('Solicitud de Certificación CATE', attachment=True,
                                   help='Solicitud de Certificación CATE')
    certificado_cate = fields.Binary('Certificación CATE', attachment=True, help='Certificación CATE')
    solicitud_cp = fields.Binary('Solicitud de CP', attachment=True, help='Solicitud de CP')
    certificado_cp = fields.Binary('Certificación CP', attachment=True, help='Certificación CP')
    objeto = fields.Text('Objeto de Contratación', help='Objeto de Contratación')
    condicion_pago_id = fields.Many2one('com.condicionpago', string='Condición de pago', help='Condición de pago')
    plazo_ejecucion_id = fields.Many2one('com.plazoejecucion', string='Plazo de ejecución', help='Plazo de Ejecución')
    modalidad_ejecucion_id = fields.Many2one('com.modalidadejecucion', string='Modalidad de ejecución', help='Modalidad de ejecución')
    proveedor_orden_ids = fields.One2many('prv.proveedororden', 'orden_id', string='Proveedores Participantes', help='Lista de Proveedor', ondelete='cascade')
    proveedor_adjudicado_id = fields.Many2one('prv.proveedororden', string='Proveedores Adjudicado', help='Proveedor Adjudicado', ondelete='cascade')
    currency_id = fields.Many2one('res.currency', "Currency")
    proveedor_id = fields.Many2one(related='proveedor_adjudicado_id.proveedor_id', readonly=True)
    fecha_entrega = fields.Date(related='proveedor_adjudicado_id.fecha_entrega', readonly=True)
    anticipo = fields.Boolean(related='proveedor_adjudicado_id.anticipo', readonly=True)
    notas = fields.Text(related='proveedor_adjudicado_id.notas', readonly=True)
    calidad = fields.Selection(related='proveedor_adjudicado_id.calidad', readonly=True)
    ponderacion = fields.Integer(related='proveedor_adjudicado_id.ponderacion', readonly=True)
    proveedor_orden_detalle_ids = fields.One2many(related='proveedor_adjudicado_id.proveedor_orden_detalle_ids',
                                                  readonly=True)
    total = fields.Monetary(related='proveedor_adjudicado_id.total', readonly=True)
    subtotal_cero = fields.Monetary(related='proveedor_adjudicado_id.subtotal_cero', readonly=True)
    subtotal_impuesto = fields.Monetary(related='proveedor_adjudicado_id.subtotal_impuesto', readonly=True)
    iva = fields.Monetary(related='proveedor_adjudicado_id.iva', readonly=True)

    total_certificado = fields.Monetary('Valor certificado total')
    flag_tipo = fields.Char('Seleccione un tipo de Compra', compute='_compute_tipo_producto_ids', required=True)

    @api.depends('tipo_producto_ids')
    def _compute_tipo_producto_ids(self):
        for record in self:
            record.flag_tipo = record.tipo_producto_ids and len(record.tipo_producto_ids) or False
    
    def calcular_adjudicado(self):
        for record in self:
            if record.proveedor_orden_ids:
                provedores = sorted(record.proveedor_orden_ids,
                                    key=lambda proveedor: (proveedor.total, proveedor.ponderacion), reverse=True)
                record.proveedor_adjudicado_id = provedores[0]
        return True

    def copiar(self):
        segundo = False
        for record in self:
            if record.proveedor_orden_ids:
                res = record.proveedor_orden_ids[0].copy()
            else:
                res = record.proveedor_orden_ids.create({'orden_id': self.id})
            list_ids = [tipo.id for tipo in record.tipo_producto_ids]
        return {
            "type": "ir.actions.act_window",
            "name": "Nueva Cotización",
            "res_model": "prv.proveedororden",
            "res_id": res.id,
            "target": "new",
            "view_type": "form",
            "view_mode": "form",
            "context": {
                'default_tipo_producto_ids': list_ids
            }
        }

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.codigo) + ' ' + str(record.descripcion)))
        return result

    @api.onchange('certificacion_id')
    def _onchange_certificacion_id(self):
        self.certificado_ids = False
    @api.constrains('certificado_ids', 'proveedor_orden_ids')
    def _check_certificado_ids(self):
        for record in self:
            record.total_certificado = sum(certificado.valor for certificado in record.certificado_ids)
            list_items = [certificadoorden.certificado_id.item_id.id for certificadoorden in record.certificado_ids]
            list_proveedor = [proveedororden.proveedor_id.id for proveedororden in record.proveedor_orden_ids]
            list_proveedor_valor = [proveedor.id for proveedor in record.proveedor_orden_ids if proveedor.total  > record.total_certificado]
            if(len(list_items) != len(set(list_items))):
                raise ValidationError('Existe duplicación de items - estructuras.')
            if(len(list_proveedor) != len(set(list_proveedor))):
                raise ValidationError('Existe dos proveedores iguales participando.')
            if(len(list_proveedor_valor) > 0):
                raise ValidationError('El valor total de un proveedor supera el valor de los certificados.')
            if(record.total_certificado == 0):
                raise ValidationError('El total certificado debe ser mayor que 0.')
            
class CertificadoOrden(models.Model):
    _name = 'com.certificadoorden'
    _description = 'Compras - Certificado - Orden'
    _rec_name = 'certificado_id'
    
    currency_id = fields.Many2one('res.currency', "Currency")
    orden_id = fields.Many2one('com.orden', string='Orden', required=True, ondelete='cascade')
    certificado_id = fields.Many2one('pre.certificado', string='Certificado', required=True)
    valor = fields.Monetary('Valor', required=True)
    certificacion_id = fields.Many2one(related='certificado_id.certificacion_id', readonly=True, store=False)
    valor_certificado = fields.Monetary(readonly=True, store=False, compute="_compute_certificado_id", string="Valor Disponible")

    @api.depends('certificado_id')
    def _compute_certificado_id(self):
        for record in self:
            record.valor_certificado = 0
            if(record.certificado_id):
                record.valor_certificado = record.certificado_id.valor_certificado - sum(certicadoorden.valor for certicadoorden in self.env[self._name].search([('certificado_id.id', '=', record.certificado_id.id)]) if certicadoorden.orden_id.id != record.orden_id.id)

    @api.onchange('valor')
    def _check_valor(self):
        if(self.valor > self.valor_certificado and self.valor > 0):
            raise ValidationError("El valor debe ser positivo y menor que valor certificado")                
    

class PlazoEjecucion(models.Model):
    _name = 'com.plazoejecucion'
    _description = 'Compras - Plazo de Ejecucion'
    _rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    estado = fields.Boolean('Estado', default=True, help='Estado')


class ModalidadEjecucion(models.Model):
    _name = 'com.modalidadejecucion'
    _description = 'Compras - Modalidad de Ejecucion'
    _rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    estado = fields.Boolean('Estado', default=True, help='Estado')


class CondicionPago(models.Model):
    _name = 'com.condicionpago'
    _description = 'Compras - Condicion de Pago'
    _rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')
    estado = fields.Boolean('Estado', default=True, help='Estado')
