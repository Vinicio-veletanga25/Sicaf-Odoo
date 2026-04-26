# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

#ORDEN DE BODEGA HACE REFERENCIA A AL ORDEN DE REQUERIMIENTO

from odoo import api, fields, models
from datetime import datetime
from odoo.exceptions import ValidationError
from .inv_Egreso import Egreso as egr
    
def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0')+1)
    return numero.zfill(tam)

def compute_default_fecha():
    now = datetime.now()
    fecha = now.strftime("%d-%m-%Y ")
    return fecha

class OrdenBodega(models.Model):
    _name = 'inv.ordenbodega.ordenbodega'
    _description = 'Inventario - Orden - Requerimiento'

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
#            result.append((record.id, record.codigo +' '+record.bodega_id.codigo+' '+record.bodega_id.Denominacion))
        return result

    @api.model
    def create(self,values):
        res = super(OrdenBodega,self).create(values)
        for record in res:
            record.state='registrado'
        return res

    @api.onchange('cuenta')
    def limpiarProductos(self):
        for record in self:
            record.linea_orden_bodega_detalle_ids=False
    
    #FILTRO PARA SELECCIONAR LAS BODEGAS 
    @api.onchange('bodega_id')
    def obtenerBodega(self):
        kardex = self.env['inv.kardex.kardex'].search(['&',('bodega_id', 'like','%'),('cuenta','like','%')])
        lista = []
        for x in kardex:
            bodega = x.bodega_id.id
            if bodega is not lista:
                lista.append(bodega)
        domain = []
        domain.append(('id', 'in', lista))
        return {'domain': {'bodega_id': domain}}

    #FILTRO PARA SELECCIONAR LAS CUENTAS QUE PERTENECEN A UNA BODEGA
    @api.onchange('bodega_id')
    def obtenerCuenta(self):
        kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id)])
        lista = []
        self.cuenta=False
        for x in kardex:
            cuenta = x.cuenta
            if cuenta is not lista:
                lista.append(cuenta)
        domain = []
        domain.append(('codigo', 'in', lista))
        return {'domain': {'cuenta': domain}}

    #FILTRO PARA SELECCIONAR LOS AUXILIARES QUE PERTENECEN A LA BODEGA Y CUENTA
    @api.onchange('cuenta')
    def obtener_aux1(self):
        kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta.codigo)])
        lista = []
        self.auxiliar1=False
        self.auxiliar2=False
        for x in kardex:
            if x.auxiliar1.id:
                if x.auxiliar1.id is not lista:
                    lista.append(x.auxiliar1.id)
        domain = []
        domain.append(('id','in',lista))
        return {'domain':{'auxiliar1':domain}}
    
    #FILTRO PARA SELECCIONAR LOS AUXILIARES QUE PERTENECEN A LA BODEGA, CUENTA
    @api.onchange('auxiliar1')
    def obtener_aux2(self):
        kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta.codigo)])
        lista = []
        self.auxiliar2=False
        for x in kardex:
            if x.auxiliar2.id:
                if x.auxiliar2.id is not lista:
                    lista.append(x.auxiliar2.id)
        domain = []
        domain.append(('id','in',lista))
        return {'domain':{'auxiliar2':domain}}
    
    #FILTRO PARA SELECCIONAR LOS AUXILIARES QUE PERTENECEN A LA BODEGA Y CUENTA
    @api.onchange('auxiliar2')
    def obtener_aux3(self):
        kardex_aux=None
        lista = []
        kardex_aux = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta.codigo),('auxiliar1','=',self.auxiliar1.id),('auxiliar2','=',self.auxiliar2.id)])
        self.auxiliar3=False
        if kardex_aux:
            for x in kardex_aux:
                if x.auxiliar3.id is not lista:
                    lista.append(x.auxiliar3.id)
        domain = []
        domain.append(('id','in',lista))
        return {'domain':{'auxiliar3':domain}}
    
    @api.onchange('auxiliar3')
    def obtener_auxiliares(self):
        kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta.codigo),('auxiliar1','=',self.auxiliar1.id),('auxiliar2','=',self.auxiliar2.id),('auxiliar3','=',self.auxiliar3.id)])
        for index,x in enumerate(kardex):
            if index==0:
                self.auxiliar1_cod=x.auxiliar1_cod
                self.auxiliar2_cod=x.auxiliar2_cod
                self.auxiliar3_cod=x.auxiliar3_cod
                self.auxiliar1_des=x.auxiliar1_des
                self.auxiliar2_des=x.auxiliar2_des
                self.auxiliar3_des=x.auxiliar3_des
    

    #METODOS PARA CAMBIAR LOS ESTADOS QUE TIENE LA ORDEN DE REQUERIMIENTO
    def regresar_registrado(self):
        self.state ='registrado'

    def cambiar_solicitado(self):
        self.state = 'solicitado'

    def cambiar_aprobado(self):
        self.state = 'aprobado'
        
    fechaOrden = fields. Char('Fecha de Orden', required=True, help='Fecha de Orden', readonly=True, default=lambda self: compute_default_fecha())
    codigo = fields.Char('Codigo', required=True, size=4, readonly=True,default=lambda self: compute_default_codigo(self, 4), help='Codigo')
    bodega_id = fields.Many2one('inv.bod.centrogestor', String='Bodega', required=True)
    cuenta = fields.Many2one('ges.cat.cue.cuenta', String='Cuenta', required=True)
    auxiliar1=fields.Many2one('pre.pro.productoinstitucional')
    auxiliar2=fields.Many2one('pre.pro.proyecto')
    auxiliar3=fields.Many2one('pre.pro.actividad')
    idSolicitante = fields.Char('Solicitante', required=True, default="LEONEL MESSI")
    cargo = fields.Char('Cargo', required=True, default="ADMINISTRADOR")
    unidad = fields.Char('Unidad', required=True, default="ADMINISTRACION")
    idAutorizador = fields.Char('Autorizador', required=True, default="ANDREA PIRLO")
    unidad2 = fields.Char('Unidad', required=True,default="FINANCIERA")  
    linea_orden_bodega_detalle_ids=fields.One2many('inv.ordenbodega.ordenbodegadetalle','orden_bodega_id')
    state = fields.Selection([('registrado','REGISTRADO'),('solicitado','SOLICITADO'),('aprobado','APROBADO')])
    state1 = fields.Selection([('generado','Generado'),('parcial','PARCIAL'),('completado','COMPLETADO')],default='generado')

    auxiliar1_des=fields.Char('AUXILIAR1')
    auxiliar2_des=fields.Char('AUXILIAR2')
    auxiliar3_des=fields.Char('AUXILIAR3')
    auxiliar1_cod=fields.Char('AUXILIAR1')
    auxiliar2_cod=fields.Char('AUXILIAR2')
    auxiliar3_cod=fields.Char('AUXILIAR3')

  
class OredenBodegaDetalle(models.Model):
    _name = 'inv.ordenbodega.ordenbodegadetalle'
    _description = 'Inventario - Orden - Requerimiento - Detalle'
    
    orden_bodega_id = fields.Many2one('inv.ordenbodega.ordenbodega')
    producto_id = fields.Many2one('prd.producto',string='Producto',required=True)
    q_saldoInicial=fields.Integer('Q_INICIAL',help='Q_INICIAL',store=True)
    q_saldoSolicitado=fields.Integer('Q_SOLICITADO',help='Q_SALDO SOLICITADO',store=True)
    q_saldoFinal=fields.Integer('Q_SALDO FINAL',help='Q_SALDO FINAL',store=True)

    #FILTRO PARA QUE NO SE REPITAN LOS PRODUCTOS YA SELECCIONADOS
    @api.onchange('producto_id')
    def obtenerProductos(self):
        producto_id = list(self.env['inv.kardex.kardex'].search([('cuenta', '=', self.orden_bodega_id.cuenta.codigo),('bodega_id','=',self.orden_bodega_id.bodega_id.id)
        ,('auxiliar1','=',self.orden_bodega_id.auxiliar1.id),('auxiliar2','=',self.orden_bodega_id.auxiliar2.id),('auxiliar3','=',self.orden_bodega_id.auxiliar3.id)]).mapped('producto_id.id'))        
        lista = []
        for index,record in enumerate(producto_id):
            if producto_id[index] is not lista:
                lista.append(producto_id[index])
            lista=list(set(lista))
        lista1=[]
        for record in self.orden_bodega_id:
            for x in record.linea_orden_bodega_detalle_ids:
                if x.producto_id is not lista1:
                    lista1.append(x.producto_id.id)
        lista=list(set(lista) - set(lista1))
        domain = []
        domain.append(('id', 'in', lista))
        return {'domain': {'producto_id':domain}}
    
    #SE CALCULA LA CANTIDAD PRODUCTOS EXISTENTES EN EL KARDEX DE ACUERDO AL TIPO DE METODO QUE TENGA
    @api.onchange('producto_id')
    def obtenerSaldo(self):
        kardex=self.env['inv.kardex.kardex'].search([('producto_id','=',self.producto_id.id),('auxiliar1','=',self.orden_bodega_id.auxiliar1.id),
        ('auxiliar2','=',self.orden_bodega_id.auxiliar2.id),('auxiliar3','=',self.orden_bodega_id.auxiliar3.id),('bodega_id','=',self.orden_bodega_id.bodega_id.id)])
        detalle_kardex=self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',kardex.id)])
        suma=0
        for detalles in detalle_kardex:
            if kardex.metodo_kardex!='PROMEDIO PONDERADO':
                if detalles.descripcion=='ARRASTRE':
                    suma+=detalles.q_bodega
            else:
                suma=detalles.q_bodega
        self.q_saldoInicial=suma        

    @api.onchange('q_saldoSolicitado')
    def obtenerSaldoFinal(self):
        if self.q_saldoInicial>=self.q_saldoSolicitado:
            self.q_saldoFinal=self.q_saldoInicial-self.q_saldoSolicitado
        else:
            raise ValidationError('SALDO SOLICITADO NO PUEDE SER MAYOR QUE SALDO INICIAL')

    @api.constrains('q_saldoSolicitado')
    def _check_total_cen_costo(self):
        for record in self:
            if record.q_saldoSolicitado<=0:
                raise ValidationError("SALDO SOLICITADO NO DEBE DER MAYOR A CERO")

class GenerarEgreso(models.TransientModel):
    _name = 'inv.generar.egreso'
    _description = 'Inventario - Generar - Egreso'

    #SE GENERAN LOS EGRESOS DE FORMA AUTOMATICA UNA VEZ SELECCIONADAS LAS ORDENES DE REQUERIMIENTO QUE HAN SIDO APROBADAS PERO NO SE HA GENERADO UN EGRESEO
    def generar_egreso(self):
        metodo_kardex = ''
        active_ids = self._context.get('active_ids', []) or []
        for record in self.env['inv.ordenbodega.ordenbodega'].browse(active_ids):
            egreso=self.env['inv.egreso.egreso'].create({'bodega_id':record.bodega_id.id,'orden_requerimiento_id':record.id,'cuenta':record.cuenta.id,'auxiliar1':record.auxiliar1.id,'idSolicitante':record.idSolicitante,'idAutorizador':record.idAutorizador,
            'unidad':record.unidad,'unidad2':record.unidad2,'cargo':record.cargo,
            'auxiliar2':record.auxiliar2.id,'auxiliar3':record.auxiliar3.id,'auxiliar1_des':record.auxiliar1_des,'auxiliar2_des':record.auxiliar2_des,'auxiliar3_des':record.auxiliar3_des,
            'auxiliar1_codigo':record.auxiliar1_cod,'auxiliar2_codigo':record.auxiliar2_cod,'auxiliar3_codigo':record.auxiliar3_cod,'cuenta_codigo':record.cuenta.codigo,'cuenta_descripcion':record.cuenta.descripcion})
            saldo_total=0
            for index,detalles in enumerate(record.linea_orden_bodega_detalle_ids):
                kardex=self.env['inv.kardex.kardex'].search([('producto_id','=',detalles.producto_id.id),('auxiliar1','=',record.auxiliar1.id),('auxiliar2','=',record.auxiliar2.id),
                ('auxiliar3','=',record.auxiliar3.id),('bodega_id','=',record.bodega_id.id)])
                metodo_kardex=kardex.metodo_kardex
                if index==0:
                    egreso.write({'metodo_kardex':metodo_kardex})
                valor_total=0
                valor_unitario=0
                if kardex:
                    if kardex.metodo_kardex=='PROMEDIO PONDERADO':
                        detalle_kardex=self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',kardex.id)]).mapped('v_unitario')
                        valor_total= round((detalles.q_saldoSolicitado*detalle_kardex[-1]),2)
                        valor_unitario=detalle_kardex[-1]
                    else:
                        detalle_kardex=self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',kardex.id),('descripcion','like','ARRASTRE')]).mapped('v_unitario')
                        if detalle_kardex:
                            if kardex.metodo_kardex=='FIFO':          
                                valor_total= round((detalles.q_saldoSolicitado*detalle_kardex[0]),2)
                                valor_unitario=detalle_kardex[0]
                            else:
                                if kardex.estado_inverso=='INVERSO':
                                    valor_total= round((detalles.q_saldoSolicitado*detalle_kardex[0]),2)
                                    valor_unitario=detalle_kardex[0]
                                else:
                                    valor_total= round((detalles.q_saldoSolicitado*detalle_kardex[-1]),2)
                                    valor_unitario=detalle_kardex[-1]
                saldo_total += valor_total
                self.env['inv.egreso.linea'].create({'orden_egreso_id':egreso.id,'producto_id':detalles.producto_id.id,'cantidad':detalles.q_saldoSolicitado,'valor_unitario':valor_unitario,'valor_total':valor_total})
            egreso.write({'saldo_total':saldo_total,'state':'aprobado'})
            if metodo_kardex=='FIFO':
                egr.metodo_fifo(egreso)
            if metodo_kardex=='LIFO':
                egr.metodo_lifo(egreso)
            if metodo_kardex=='PROMEDIO PONDERADO':
                egr.metodo_promedio(egreso)