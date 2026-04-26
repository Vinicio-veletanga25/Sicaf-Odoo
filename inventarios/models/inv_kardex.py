# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from datetime import datetime

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)

class Kardex(models.Model):
    _name = 'inv.kardex.kardex'
    _description = '(NULL)'
    #_rec_name = ''
    @api.depends('lineaDetalle_ids')
    def calcular_total_saldos(self):
        for record in self:
            suma=0
            saldo_final=0
            if record.metodo_kardex!='PROMEDIO PONDERADO':
                for detalles in record.lineaDetalle_ids:
                    if detalles.descripcion=='ARRASTRE':
                        suma+=detalles.q_bodega
                        saldo_final+=detalles.s_final
                record.saldoFinal=saldo_final
                record.qBodega=suma
            else:
                for detalles in record.lineaDetalle_ids:
                    record.qBodega=detalles.q_bodega
                    record.saldoFinal=detalles.s_final
                    record.valorUnitario=detalles.v_unitario

    codigo = fields.Char('KARDEX No.',default=lambda self:compute_default_codigo(self,3),size=3,readonly=True)
    producto_id = fields.Many2one('prd.producto',string='Producto')
    bodega_id = fields.Many2one('inv.bod.centrogestor')
    cuenta = fields.Char('CUENTA')
    auxiliar1=fields.Many2one('pre.pro.productoinstitucional')
    auxiliar2=fields.Many2one('pre.pro.proyecto')
    auxiliar3=fields.Many2one('pre.pro.actividad')
    anioArrastre = fields.Char('Año Arrastre')
    qBodega = fields.Integer('Q_Bodega',compute=calcular_total_saldos, store=True)
    valorUnitario = fields.Float('V_Unitario')
    saldoFinal = fields.Float('S_Final')
    lineaDetalle_ids = fields.One2many('inv.kardex.kardexdetalle','kardex_id')
    saldo_total_bodega = fields.Float('SALDO TOTAL BODEGA')
    metodo_kardex=fields.Char('METODO KARDEX')
    estado_inverso=fields.Char('INVERSO')

    auxiliar1_des=fields.Char('AUXILIAR1')
    auxiliar2_des=fields.Char('AUXILIAR2')
    auxiliar3_des=fields.Char('AUXILIAR3')
    auxiliar1_cod=fields.Char('AUXILIAR1')
    auxiliar2_cod=fields.Char('AUXILIAR2')
    auxiliar3_cod=fields.Char('AUXILIAR3')

class kardexDetalle(models.Model):
    _name = 'inv.kardex.kardexdetalle'
    _description = '(NULL)'
    kardex_id=fields.Many2one('inv.kardex.kardex')
    fecha = fields.Char('FECHA')
    descripcion = fields.Char('DESCRIPCION')
    comprobante_ingreso = fields.Char('COMP.INGRESO')
    q_bodega_ingreso=fields.Float('CANTIDAD')
    v_unitario_ingreso = fields.Float('VALOR INGRESO')
    s_final_ingreso = fields.Float('SALDO INGRESO')
    comprobante_egreso = fields.Char('COMP.EGRESO')
    q_bodega_egreso = fields.Float('CANTIDAD')
    v_unitario_egreso = fields.Float('VALOR EGRESO')
    s_final_egreso = fields.Float('SALDO EGRESO')

    q_bodega = fields.Float('CANTIDAD EN BODEGA')
    v_unitario = fields.Float('VALO UNITARIO')
    s_final = fields.Float('SALDO')






    

   


