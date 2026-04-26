
# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from num2words import num2words
from odoo.exceptions import ValidationError
from datetime import datetime

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0')+1)
    return numero.zfill(tam)

def compute_default_fecha():
    now = datetime.now()
    fecha = now.strftime("%d-%m-%Y ")
    return fecha

class Egreso(models.Model):
    _name = 'inv.egreso.egreso'
    _description = 'Inventario - Egreso'
    #_rec_ame = 'id_egreso'
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
#            result.append((record.id, record.codigo +' '+record.bodega_id.codigo+' '+record.bodega_id.Denominacion))
        return result

    #SE SOBRESCRIBE EL METODO CREATE EN EL EGRESO PARA VALIDAR SI EL EGRESO REALIZADO ES PARCIAL O COMPLETO
    @api.model
    def create(self,values):
        res = super(Egreso,self).create(values)
        for record in res:
            record.state='registrado'
            con=0
            for x in record.linea_egreso_detalle_ids:
                if x.state=='parcial':
                    con += 1
            if con>0:
                orden=self.env['inv.ordenbodega.ordenbodega'].search([['id','=',record.orden_requerimiento_id.id]])
                if orden.state1=='generado':
                    orden.write({'state1':'parcial'})
            if con==0:
                orden=self.env['inv.ordenbodega.ordenbodega'].search([['id','=',record.orden_requerimiento_id.id]])
                orden.write({'state1':'completado'})
        return res

    #CODFICACION DEL METODO FIFO CUANDO SE REALIZA UN EGRESO 
    def metodo_fifo(self):
        for record in self:
            for id_producto in record.linea_egreso_detalle_ids:
                if id_producto.cantidad>0:
                    kardex = None
                    kardex = self.env['inv.kardex.kardex'].search([['producto_id','=',id_producto.producto_id.id],['auxiliar1','=',record.auxiliar1.id],['auxiliar2','=',record.auxiliar2.id],
                    ['auxiliar3','=',record.auxiliar3.id],['bodega_id','=',record.bodega_id.id]])
                    kardex_detalle = list(self.env['inv.kardex.kardexdetalle'].search([['kardex_id','=',kardex.id],['descripcion','=','ARRASTRE']]))
                    total_saldos=len(kardex_detalle)
                    estado='ARRASTRE'
                    iteraciones=0
                    if kardex_detalle:
                        if id_producto.cantidad <= kardex_detalle[0].q_bodega:
                            q_bodega=kardex_detalle[0].q_bodega-id_producto.cantidad
                            v_unitario=kardex_detalle[0].v_unitario
                            s_final=q_bodega*v_unitario
                            kardex_detalle[0].write({'descripcion':'ARRASTRADO'})
                            iteraciones=1
                            if s_final == 0:
                                estado='ARRASTRADO'
                            self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                            'comprobante_egreso':record.codigo,'q_bodega_egreso':id_producto.cantidad,'v_unitario_egreso':id_producto.valor_unitario,'s_final_egreso':id_producto.valor_total,
                            'fecha': record.fechaEgreso,'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
                        else:
                            cantidad_aux=id_producto.cantidad
                            con=0
                            aux=0
                            for i in range(0,len(kardex_detalle)):
                                if id_producto.cantidad >= aux:
                                    con+=1
                                    aux+=kardex_detalle[i].q_bodega
                            for i in range(0,con):
                                if i<(con-1):
                                    cantidad_aux=cantidad_aux-kardex_detalle[i].q_bodega
                                    if cantidad_aux <= kardex_detalle[i].q_bodega and cantidad_aux>=0: 
                                        q_bodega=kardex_detalle[i].q_bodega
                                        v_unitario=kardex_detalle[i].v_unitario
                                        s_final=q_bodega*v_unitario
                                        kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                        estado='ARRASTRADO'
                                        self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                        'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                        'fecha': record.fechaEgreso,'q_bodega':0,'v_unitario':0,'s_final':0})
                                    else:
                                        q_bodega=kardex_detalle[i].q_bodega
                                        v_unitario=kardex_detalle[i].v_unitario
                                        s_final=q_bodega*v_unitario
                                        kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                        estado='ARRASTRADO'
                                        self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                        'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                        'fecha': record.fechaEgreso,'q_bodega':0,'v_unitario':0,'s_final':0})
                                        if cantidad_aux <= kardex_detalle[i].q_bodega:
                                            q_bodega=kardex_detalle[i+1].q_bodega-cantidad_aux
                                            v_unitario=kardex_detalle[i+1].v_unitario
                                            s_final=q_bodega*v_unitario
                                            kardex_detalle[i+1].write({'descripcion':'ARRASTRADO'})
                                            estado='ARRASTRE'
                                            self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                            'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                            'fecha': record.fechaEgreso,'q_bodega':cantidad_aux,'v_unitario':v_unitario,'s_final':s_final})
                                if kardex_detalle[i].descripcion=='ARRASTRE':
                                    cantidad_aux=abs(cantidad_aux)
                                    q_bodega=kardex_detalle[i].q_bodega-cantidad_aux
                                    v_unitario=kardex_detalle[i].v_unitario
                                    s_final=q_bodega*v_unitario
                                    s_egreso=cantidad_aux*v_unitario
                                    kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                    estado='ARRASTRE'
                                    if s_final == 0:
                                        estado='ARRASTRADO'
                                    self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                    'comprobante_egreso':record.codigo,'q_bodega_egreso':cantidad_aux,'v_unitario_egreso':v_unitario,'s_final_egreso':s_egreso,
                                    'fecha': record.fechaEgreso,'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
                                iteraciones+=1                                                               
                        for replicar in kardex_detalle[iteraciones:total_saldos]:
                            replicar.copy({'fecha': record.fechaEgreso,'comprobante_ingreso':' ','q_bodega_ingreso':0,'v_unitario_ingreso':0,'s_final_ingreso':0,'comprobante_egreso':' ','q_bodega_egreso':0,'v_unitario_egreso':0,'s_final_egreso':0})
                            replicar.write({'descripcion':'ARRASTRADO'}) 

    #CODIFICACION DEL METODO LIFO CUANDO SE REALIZA UN EGRESO        
    def metodo_lifo(self):
        for record in self:
            for id_producto in record.linea_egreso_detalle_ids:
                if id_producto.cantidad>0:
                    kardex = None
                    kardex = self.env['inv.kardex.kardex'].search([['producto_id','=',id_producto.producto_id.id],['auxiliar1','=',record.auxiliar1.id],['auxiliar2','=',record.auxiliar2.id],
                    ['auxiliar3','=',record.auxiliar3.id],['bodega_id','=',record.bodega_id.id]])
                    kardex_detalle = list(self.env['inv.kardex.kardexdetalle'].search([['kardex_id','=',kardex.id],['descripcion','=','ARRASTRE']]))
                    if kardex.estado_inverso!="INVERSO":
                        kardex_detalle.reverse()
                        kardex.write({'estado_inverso':'INVERSO'})
                    total_saldos=len(kardex_detalle)
                    estado='ARRASTRE'
                    iteraciones=0
                    if kardex_detalle:
                        if id_producto.cantidad <= kardex_detalle[0].q_bodega:
                            q_bodega=kardex_detalle[0].q_bodega-id_producto.cantidad
                            v_unitario=kardex_detalle[0].v_unitario
                            s_final=q_bodega*v_unitario
                            kardex_detalle[0].write({'descripcion':'ARRASTRADO'})
                            iteraciones=1
                            if s_final == 0:
                                estado='ARRASTRADO'
                            self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                            'comprobante_egreso':record.codigo,'q_bodega_egreso':id_producto.cantidad,'v_unitario_egreso':id_producto.valor_unitario,'s_final_egreso':id_producto.valor_total,
                            'fecha': record.fechaEgreso,'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
                        else:
                            cantidad_aux=id_producto.cantidad
                            con=0
                            aux=0
                            for i in range(0,len(kardex_detalle)):
                                if id_producto.cantidad >= aux:
                                    con+=1
                                    aux+=kardex_detalle[i].q_bodega
                            for i in range(0,con):
                                if i<(con-1):
                                    cantidad_aux=cantidad_aux-kardex_detalle[i].q_bodega
                                    if cantidad_aux <= kardex_detalle[i].q_bodega and cantidad_aux>=0: 
                                        q_bodega=kardex_detalle[i].q_bodega
                                        v_unitario=kardex_detalle[i].v_unitario
                                        s_final=q_bodega*v_unitario
                                        kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                        estado='ARRASTRADO'
                                        self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                        'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                        'fecha': record.fechaEgreso,'q_bodega':0,'v_unitario':0,'s_final':0})
                                    else:
                                        q_bodega=kardex_detalle[i].q_bodega
                                        v_unitario=kardex_detalle[i].v_unitario
                                        s_final=q_bodega*v_unitario
                                        kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                        estado='ARRASTRADO'
                                        self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                        'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                        'fecha': record.fechaEgreso,'q_bodega':0,'v_unitario':0,'s_final':0})
                                        if cantidad_aux <= kardex_detalle[i].q_bodega:
                                            q_bodega=kardex_detalle[i+1].q_bodega-cantidad_aux
                                            v_unitario=kardex_detalle[i+1].v_unitario
                                            s_final=q_bodega*v_unitario
                                            kardex_detalle[i+1].write({'descripcion':'ARRASTRADO'})
                                            estado='ARRASTRE'
                                            self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                            'comprobante_egreso':record.codigo,'q_bodega_egreso':q_bodega,'v_unitario_egreso':v_unitario,'s_final_egreso':s_final,
                                            'fecha': record.fechaEgreso,'q_bodega':cantidad_aux,'v_unitario':v_unitario,'s_final':s_final})
                                if kardex_detalle[i].descripcion=='ARRASTRE':
                                    cantidad_aux=abs(cantidad_aux)
                                    q_bodega=kardex_detalle[i].q_bodega-cantidad_aux
                                    v_unitario=kardex_detalle[i].v_unitario
                                    s_final=q_bodega*v_unitario
                                    s_egreso=cantidad_aux*v_unitario
                                    kardex_detalle[i].write({'descripcion':'ARRASTRADO'})
                                    estado='ARRASTRE'
                                    if s_final == 0:
                                        estado='ARRASTRADO'
                                    self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex.id,'descripcion':estado,
                                    'comprobante_egreso':record.codigo,'q_bodega_egreso':cantidad_aux,'v_unitario_egreso':v_unitario,'s_final_egreso':s_egreso,
                                    'fecha': record.fechaEgreso,'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
                                iteraciones+=1
                        for replicar in kardex_detalle[iteraciones:total_saldos]:
                            replicar.copy({'fecha': record.fechaEgreso,'comprobante_ingreso':' ','q_bodega_ingreso':0,'v_unitario_ingreso':0,'s_final_ingreso':0,'comprobante_egreso':' ','q_bodega_egreso':0,'v_unitario_egreso':0,'s_final_egreso':0})
                            replicar.write({'descripcion':'ARRASTRADO'}) 
    
    #CODIFICACION DEL METODO PROMEDIO PONDERADO CUANDO SE GENERA UN EGRESO    
    def  metodo_promedio(self):
        for record in self:
            for id_producto in record.linea_egreso_detalle_ids:
                if id_producto.cantidad>0:
                    kardex = self.env['inv.kardex.kardex'].search([['producto_id','=',id_producto.producto_id.id],['auxiliar1','=',record.auxiliar1.id],['auxiliar2','=',record.auxiliar2.id],
                    ['auxiliar3','=',record.auxiliar3.id],['bodega_id','=',record.bodega_id.id]])
                    kardex_detalle = list(self.env['inv.kardex.kardexdetalle'].search([['kardex_id','=',kardex.id]]))
                    
                    q_bodega=kardex_detalle[-1].q_bodega-id_producto.cantidad
                    s_final=kardex_detalle[-1].s_final-id_producto.valor_total
                    if q_bodega != 0:                
                        v_unitario=s_final/q_bodega
                    else:
                        v_unitario=0
                    self.env['inv.kardex.kardexdetalle'].create({'fecha':record.fechaEgreso,'comprobante_egreso':record.codigo,'q_bodega_egreso':id_producto.cantidad,
                    'v_unitario_egreso':id_producto.valor_unitario,'s_final_egreso':id_producto.valor_total,'kardex_id':kardex.id,
                    'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
    
    #FILTRO PARA MOSTRAR SOLO LAS BODEGAS CON ORDENES DE REQUERIMIENTO NO DESPACHADAS O EN ESTADO PARCIAL
    @api.onchange('bodega_id')
    def obtenerBodega(self):
        orden_requerimiento = self.env['inv.ordenbodega.ordenbodega'].search(['&',('bodega_id','like','%'),('cuenta','like','%'),('state','=','aprobado'),'|',('state1','=','generado'),('state1','=','parcial')])
        lista = []
        for x in orden_requerimiento:
            bodega = x.bodega_id.id
            if bodega is not lista:
                lista.append(bodega)
        domain = []
        domain.append(('id', 'in', lista))
        return {'domain': {'bodega_id': domain}}
    
    #FILTRO PARA MOSTRAR LAS ORDENES DE REQUERIMIENTO NO DESPACHADAS O EN ESTADO PARCIAL QUE PERTENESEN A LA BODEGA SELECCIONADA
    @api.onchange('bodega_id')
    def obtnerOrdenes(self):
        ingreso = self.env['inv.ordenbodega.ordenbodega'].search([('bodega_id', '=', self.bodega_id.id),('state','=','aprobado'),'|',('state1','=','generado'),('state1','=','parcial')])
        lista = []
        self.auxiliar1= False
        self.auxiliar2= False
        self.auxiliar3= False
        self.idSolicitante = False
        self.cargo = False
        self.unidad = False
        self.idAutorizador = False
        self.unidad2 = False
        self.cuenta=False
        self.orden_requerimiento_id=False
        self.linea_egreso_detalle_ids=False
        self.auxiliar1=False
        self.auxiliar2=False
        self.auxiliar3=False
        self.auxiliar1_des=False
        self.auxiliar2_des=False
        self.auxiliar3_des=False
        self.auxiliar1_codigo=False
        self.auxiliar2_codigo=False
        self.auxiliar3_codigo=False
        self.cuenta_codigo=False
        self.cuenta_descripcion=False
        self.saldo_total=False
        self.descripcion_letras=False
        for record in ingreso:
            orden = record.codigo
            if orden is not lista:
                lista.append(orden)
        domain = []
        domain.append(('codigo', 'in', lista))
        return {'domain': {'orden_requerimiento_id': domain}}
    
    #UNA VEZ SELECCIONADA LA ORDEN DE REQUERIMIENTO SE CARGAN LOS DATOS QUE TIENE LA ORDEN
    @api.onchange('orden_requerimiento_id')
    def cargarOrdenRequerimiento(self):
        orden_requerimiento = self.env['inv.ordenbodega.ordenbodega'].search([('codigo', '=', self.orden_requerimiento_id.codigo),('state','=','aprobado'),'|',('state1','=','generado'),('state1','=','parcial')])
        result = []
        self.linea_egreso_detalle_ids=False
        for record in orden_requerimiento:
            self.auxiliar1=record.auxiliar1
            self.auxiliar2=record.auxiliar2
            self.auxiliar3=record.auxiliar3
            
            self.idSolicitante = record.idSolicitante
            self.cargo = record.cargo
            self.unidad = record.unidad
            self.idAutorizador = record.idAutorizador
            self.unidad2 = record.unidad2
            self.cuenta=record.cuenta
            self.cuenta_codigo=self.cuenta.codigo
            self.cuenta_descripcion=self.cuenta.descripcion
            kardex=self.env['inv.kardex.kardex'].search([('auxiliar1','=',self.auxiliar1.id),('auxiliar2','=',self.auxiliar2.id),('auxiliar3','=',self.auxiliar3.id),('bodega_id','=',self.bodega_id.id)])
            self.auxiliar1_codigo=kardex[0].auxiliar1_cod
            self.auxiliar2_codigo=kardex[0].auxiliar2_cod
            self.auxiliar3_codigo=kardex[0].auxiliar3_cod 

            self.auxiliar1_des=kardex[0].auxiliar1_des
            self.auxiliar2_des=kardex[0].auxiliar2_des
            self.auxiliar3_des=kardex[0].auxiliar3_des

            for x in record.linea_orden_bodega_detalle_ids:
                kardex=self.env['inv.kardex.kardex'].search([('producto_id','=',x.producto_id.id),('auxiliar1','=',self.auxiliar1.id),('auxiliar2','=',self.auxiliar2.id),
                ('auxiliar3','=',self.auxiliar3.id),('bodega_id','=',self.bodega_id.id)])
                self.metodo_kardex=kardex.metodo_kardex
                detalle_kardex=None
                valor_total=0
                valor_unitario=0
                if kardex:
                    if kardex.metodo_kardex=='PROMEDIO PONDERADO':
                        detalle_kardex=self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',kardex.id)]).mapped('v_unitario')
                        valor_total= round((x.q_saldoSolicitado*detalle_kardex[-1]),2)
                        valor_unitario=detalle_kardex[-1]
                    else:
                        detalle_kardex=self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',kardex.id),('descripcion','like','ARRASTRE')]).mapped('v_unitario')
                        if kardex.metodo_kardex=='FIFO':            
                            valor_total= round((x.q_saldoSolicitado*detalle_kardex[0]),2)
                            valor_unitario=detalle_kardex[0]
                        else:
                            if kardex.estado_inverso=='INVERSO':
                                valor_total= round((x.q_saldoSolicitado*detalle_kardex[0]),2)
                                valor_unitario=detalle_kardex[0]
                            else:
                                valor_total= round((x.q_saldoSolicitado*detalle_kardex[-1]),2)
                                valor_unitario=detalle_kardex[-1]
                    egreso_parcial = self.env['inv.egreso.egreso'].search([('orden_requerimiento_id','=',self.orden_requerimiento_id.id)])
                    sum_cantidad = 0
                    cantidad = 0
                    detalle_parcial = None
                    if egreso_parcial:
                        for i in egreso_parcial:
                            detalle_parcial = self.env['inv.egreso.linea'].search([('orden_egreso_id','=',i.id)])
                            for detalle in detalle_parcial:
                                if detalle.producto_id.codigo==x.producto_id.codigo:
                                    sum_cantidad+=detalle.cantidad
                    if len(egreso_parcial)==0:
                            cantidad=x.q_saldoSolicitado
                    else:
                        cantidad=x.q_saldoSolicitado-sum_cantidad
                    if cantidad>0:
                        result.append((0,0,{'producto_id':x.producto_id,'cantidad':cantidad,'cantidad_bodega':x.q_saldoInicial,'valor_unitario':valor_unitario,
                        'valor_total':valor_total}))
            self.linea_egreso_detalle_ids = result
    
    
    @api.onchange('linea_egreso_detalle_ids','linea_egreso_detalle_ids.cantidad')
    def calcular_valor_total_prod(self):
        for record in self:
            for x in record.linea_egreso_detalle_ids:
                x.valor_total=x.cantidad*x.valor_unitario
    
    @api.onchange('linea_egreso_detalle_ids', 'linea_egreso_detalle_ids.valor_total','saldo_total')
    def calcular_valor_total(self):
        for record in self:
            if record.linea_egreso_detalle_ids:
                record.saldo_total=sum(egreso_detalle_total.valor_total for egreso_detalle_total in record.linea_egreso_detalle_ids)
                letras=str(record.saldo_total).split('.')
                record.descripcion_letras = num2words(int(letras[0]), lang='es').title() + " CON "+ letras[1]+"/100"
   
    #METODOS PARA CAMBIAR EL ESTADO DE LA ORDEN DE EGRESO 
    def regresar_registrado(self):
        self.state ='registrado'
    
    def cambiar_solicitado(self):
        self.state = 'solicitado'

    def cambiar_aprobado(self):
        metodo = self.metodo_kardex
        if metodo=='FIFO':
            self.metodo_fifo()
        if metodo=='LIFO':
            self.metodo_lifo()
        if metodo=='PROMEDIO PONDERADO':
            self.metodo_promedio()
        self.state = 'aprobado'
    
    fechaEgreso = fields.Char('Fecha de Egreso', required=True, help='Fecha de Egreso', readonly=True, default=lambda self: compute_default_fecha())
    codigo = fields.Char('Codigo', required=True,readonly=True,default=lambda self: compute_default_codigo(self, 4), help='Codigo')
    bodega_id = fields.Many2one('inv.bod.centrogestor',string='Bodega', required=True)
    orden_requerimiento_id = fields.Many2one('inv.ordenbodega.ordenbodega',string='Orden de Requerimiento', required= True)
    cuenta = fields.Many2one('ges.cat.cue.cuenta',String='Cuenta',required=True)
    auxiliar1=fields.Many2one('pre.pro.productoinstitucional')
    auxiliar2=fields.Many2one('pre.pro.proyecto')
    auxiliar3=fields.Many2one('pre.pro.actividad')
    idSolicitante = fields.Char('Solicitante',required=True)
    cargo = fields.Char('Cargo')
    unidad = fields.Char('Unidad')
    idAutorizador = fields.Char('Autorizador')
    unidad2 = fields.Char('Unidad')
    linea_egreso_detalle_ids = fields.One2many('inv.egreso.linea','orden_egreso_id')
    saldo_total=fields.Float('SALDO EN BODEGA', store=True)
    descripcion_letras = fields.Char('Total en Letras', help='Total en letras')
    metodo_kardex = fields.Char('metodo')
    state = fields.Selection([('registrado','REGISTRADO'),('solicitado','SOLICITADO'),('aprobado','APROBADO')])
    analista_bodega = fields.Binary(string='ANALISTA DE BODEGA')
    jefe_bodega = fields.Binary(string='JEFE DE BODEGA')
    administrativo_bodega = fields.Binary(string='JEFE ADMINISTRATIVO')

    auxiliar1_des=fields.Char('AUXILIAR1')
    auxiliar2_des=fields.Char('AUXILIAR2')
    auxiliar3_des=fields.Char('AUXILIAR3')

    auxiliar1_codigo=fields.Char('AUXILIAR 1')
    auxiliar2_codigo=fields.Char('AUXILIAR 2')
    auxiliar3_codigo=fields.Char('AUXILIAR 3')
    cuenta_codigo=fields.Char('CUENTA')
    cuenta_descripcion=fields.Char('CUENTA')
  
class LineaEgreso(models.Model):
    _name = 'inv.egreso.linea'

    @api.onchange('cantidad')
    def calcularTotalBodega(self):
        self.valor_total=self.cantidad*self.valor_unitario

    @api.onchange('cantidad')
    def validar_cantidad(self):
        if self.cantidad_bodega<self.cantidad:
            raise ValidationError('CANTIDAD SOLICITADA NO PUEDE SER MAYOR QUE CANTIDAD TOTAL EN BODEGA '+str(self.cantidad_bodega))
    
    @api.constrains('cantidad')
    def _check_validar_cantidad(self):
        for record in self:
            if record.cantidad<=0:
                raise ValidationError("CANTIDAD SOLICITADA NO DEBE SER MENOR A CERO")
    
    #METODO PARA VALIDAR LA CANTIDAD 
    @api.onchange('cantidad')
    def validar_egreso_parcial(self):
        egreso_parcial = self.env['inv.egreso.egreso'].search([('orden_requerimiento_id','=',self.orden_egreso_id.orden_requerimiento_id.id)])
        detalles = None
        sum_cantidad = 0
        if egreso_parcial:
            for i in egreso_parcial:
                detalles = self.env['inv.egreso.linea'].search([('orden_egreso_id','=',i.id)])
                for detalle in detalles:
                    if detalle.producto_id.codigo==self.producto_id.codigo:
                       sum_cantidad+=detalle.cantidad    
            detalle_parcial = None
            for x in self.orden_egreso_id.orden_requerimiento_id.linea_orden_bodega_detalle_ids:
                    detalle_parcial = self.env['inv.egreso.linea'].search([('orden_egreso_id','=',egreso_parcial[-1].id)])
                    for detalle in detalle_parcial:
                        if detalle.producto_id.codigo==self.producto_id.codigo and x.producto_id.codigo == self.producto_id.codigo:
                            cantidad=x.q_saldoSolicitado-sum_cantidad
                            if self.cantidad>(cantidad):
                                self.cantidad=cantidad
                                return {
                                        'warning': {
                                        'title': 'CANTIDAD',
                                        'message': 'NO PUEDE SUPERAR LA CANTIDAD FALTANTE IGUAL A: '+str(cantidad)
                                        }
                                        }
                            if self.cantidad<(cantidad):
                                self.state='parcial'
        else:
            for x in self.orden_egreso_id.orden_requerimiento_id.linea_orden_bodega_detalle_ids:
                producto = x.producto_id.codigo
                if producto == self.producto_id.codigo:
                    if self.cantidad>x.q_saldoSolicitado:
                        self.cantidad=x.q_saldoSolicitado
                        return {
                                'warning': {
                                'title': 'CANTIDAD',
                                'message': 'NO PUEDE SUPERAR LA CANTIDAD DE LA ORDEN DE REQUERIMIENTO'
                                }
                                }
                    if self.cantidad<x.q_saldoSolicitado:
                        self.state='parcial'

    @api.onchange('cantidad')
    def calcular_valor_total(self):
        self.valor_total=self.cantidad*self.valor_unitario
            
    orden_egreso_id = fields.Many2one('inv.egreso.egreso')
    producto_id = fields.Many2one('prd.producto', 'PRODUCTO', required=True)
    cantidad_bodega = fields.Integer('CANTIDAD EN BODEGA')
    cantidad = fields.Integer('CANTIDAD', help='Cantidad')
    valor_unitario=fields.Float('VALOR UNITARIO', help='Cantidad')
    valor_total=fields.Float('VALOR TOTAL',help='Valor Total')
    state = fields.Selection([('parcial','PARCIAL'),('completo','COMPLETO')],default='completo')