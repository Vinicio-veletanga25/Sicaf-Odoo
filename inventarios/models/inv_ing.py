# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from datetime import datetime
from num2words import num2words
from odoo.exceptions import ValidationError
import calendar
import re
from lxml import etree

def compute_default_codigo(self, tam):
    listado= self.env[self._name].search([])
    numero=str(int(listado[-1].codigo if listado else '0')+1)
    return numero.zfill(tam)

def compute_default_fecha():
    now = datetime.now()
    fecha = now.strftime("%d-%m-%Y ")
    return fecha

class Ingreso(models.Model):
    _name = 'inv.ing.ingreso'
    _description = 'Inventario - Ingreso'
    _rec_name = 'id_ord_comp'
    
    #METODO DE INGRESO CUANDO EL PRODUCTO ES FIFO O LIFO
    def metodo_kardex_ingreso(self,bandera):
        kardex = self.env['inv.kardex.kardex'].search([]).mapped(lambda r: str(r.producto_id.id)+str(r.auxiliar1.id)+str(r.auxiliar2.id)+str(r.auxiliar3.id)+str(r.bodega_id.id))
        kardex_orden = None
        for record in self:
            for id_producto in record.ingreso_detalle_ids:
                if id_producto.cantidad>0:
                    producto_auxiliares = str(id_producto.producto_id.id)+str(record.auxiliar1.id)+str(record.auxiliar2.id)+str(record.auxiliar3.id)+str(record.bodega_id.id)
                    if producto_auxiliares in kardex:
                        kardex_id = self.env['inv.kardex.kardex'].search([['producto_id','=',id_producto.producto_id.id],['bodega_id','=',record.bodega_id.id]]).mapped('id')
                        kardex_arrastre = list(self.env['inv.kardex.kardexdetalle'].search([['descripcion','like','ARRASTRE'],['kardex_id','=',kardex_id]]))
                        if bandera:
                            kardex_update = self.env['inv.kardex.kardex'].search([['id','=',kardex_id]])

                            if kardex_update.estado_inverso=='INVERSO':
                                kardex_update.write({'estado_inverso':''})
                                kardex_arrastre.reverse()
                        for index,replicar in enumerate(kardex_arrastre):
                            if index==0:
                                replicar.copy({'comprobante_ingreso':record.codigo,'q_bodega_ingreso':id_producto.cantidad,'v_unitario_ingreso':id_producto.valor_unitario,
                                's_final_ingreso':id_producto.valor_total,'comprobante_egreso':' ','q_bodega_egreso':0,
                                'v_unitario_egreso':0,'s_final_egreso':0,'fecha': record.fechaIngreso})
                                replicar.write({'descripcion':'ARRASTRADO'})
                            else:
                                replicar.copy({'comprobante_ingreso':' ','q_bodega_ingreso':0,'v_unitario_ingreso':0,'s_final_ingreso':0,'comprobante_egreso':' ','q_bodega_egreso':0,'v_unitario_egreso':0,'s_final_egreso':0,'fecha': record.fechaIngreso})
                                replicar.write({'descripcion':'ARRASTRADO'})
                        self.env['inv.kardex.kardexdetalle'].create({'kardex_id':kardex_id[0],'descripcion':'ARRASTRE',
                        'fecha': record.fechaIngreso,'q_bodega':id_producto.cantidad,'v_unitario':id_producto.valor_unitario,'s_final':id_producto.valor_total})                    
                    else:
                        #SI NO EXISTEN KARDEX CON ESTE PRODUCTO BODEGA,CUENTA Y AUXIALERES SE CREA UNO NUEVO EN METODO FIFO Y LIFO
                        kardex_orden=self.env['inv.kardex.kardex'].create({'producto_id': id_producto.producto_id.id,'metodo_kardex':record.tipo_kardex.descripcion,
                        'auxiliar1':record.auxiliar1.id,'auxiliar2':record.auxiliar2.id,'auxiliar3':record.auxiliar3.id,'auxiliar1_cod':record.auxiliar1_cod,
                        'auxiliar2_cod':record.auxiliar2_cod,'auxiliar3_cod':record.auxiliar3_cod,'auxiliar1_des':record.auxiliar1_des,'auxiliar2_des':record.auxiliar2_des,
                        'auxiliar3_des':record.auxiliar3_des,'bodega_id':record.bodega_id.id,'cuenta':self.cuenta})
                        self.env['inv.kardex.kardexdetalle'].create({'fecha': record.fechaIngreso,'comprobante_ingreso':record.codigo,'kardex_id':kardex_orden.id,'descripcion':'ARRASTRE',
                        'q_bodega_ingreso':id_producto.cantidad,'v_unitario_ingreso':id_producto.valor_unitario,'s_final_ingreso':id_producto.valor_total,
                        'q_bodega':id_producto.cantidad,'v_unitario':id_producto.valor_unitario,'s_final':id_producto.valor_total})
                        self.env.cr.commit()

    #METODO DE INGRESO CUANDO EL PRODUCTO ES POR EL METODO PROMEDIO PONDERADO
    def met_kard_ing_promedio(self):
        kardex = self.env['inv.kardex.kardex'].search([]).mapped(lambda r: str(r.producto_id.id)+str(r.auxiliar1.id)+str(r.auxiliar2.id)+str(r.auxiliar3.id)+str(r.bodega_id.id))
        kardex_orden = None
        for record in self:
            for id_producto in record.ingreso_detalle_ids:
                if id_producto.cantidad>0:
                    producto_auxiliares = str(id_producto.producto_id.id)+str(record.auxiliar1.id)+str(record.auxiliar2.id)+str(record.auxiliar3.id)+str(record.bodega_id.id)
                    if producto_auxiliares in kardex:  
                        kardex_id = self.env['inv.kardex.kardex'].search([['producto_id','=',id_producto.producto_id.id]]).mapped('id')
                        kardex_arrastre = list(self.env['inv.kardex.kardexdetalle'].search([['kardex_id','=',kardex_id[0]]]))
                        q_bodega=kardex_arrastre[-1].q_bodega+id_producto.cantidad
                        s_final=kardex_arrastre[-1].s_final+id_producto.valor_total
                        v_unitario=s_final/q_bodega
                        self.env['inv.kardex.kardexdetalle'].create({'fecha':record.fechaIngreso,'comprobante_ingreso':record.codigo,'q_bodega_ingreso':id_producto.cantidad,
                        'v_unitario_ingreso':id_producto.valor_unitario,'s_final_ingreso':id_producto.valor_total,'kardex_id':kardex_id[0],
                        'q_bodega':q_bodega,'v_unitario':v_unitario,'s_final':s_final})
                    else: 
                        #SI NO EXISTEN KARDEX CON ESTE PRODUCTO BODEGA,CUENTA Y AUXIALERES SE CREA UNO NUEVO EN METODO PROMEDIO PONDERADO
                        kardex_orden=self.env['inv.kardex.kardex'].create({'producto_id': id_producto.producto_id.id,'metodo_kardex':record.tipo_kardex.descripcion,
                        'auxiliar1':record.auxiliar1.id,'auxiliar2':record.auxiliar2.id,'auxiliar3':record.auxiliar3.id,'auxiliar1_cod':record.auxiliar1_cod,
                        'auxiliar2_cod':record.auxiliar2_cod,'auxiliar3_cod':record.auxiliar3_cod,'auxiliar1_des':record.auxiliar1_des,'auxiliar2_des':record.auxiliar2_des,
                        'auxiliar3_des':record.auxiliar3_des,'bodega_id':record.bodega_id.id,'cuenta':self.cuenta}) 
                        q_bodega=id_producto.cantidad
                        s_final=id_producto.valor_total
                        v_unitario=s_final/q_bodega
                        self.env['inv.kardex.kardexdetalle'].create({'fecha':record.fechaIngreso,'comprobante_ingreso':record.codigo,'q_bodega_ingreso':id_producto.cantidad,
                        'v_unitario_ingreso':id_producto.valor_unitario,'s_final_ingreso':id_producto.valor_total,'kardex_id':kardex_orden.id,'q_bodega':q_bodega,'v_unitario':v_unitario,
                        's_final':s_final})

    #SE SOBREESCRIBE EL METODO CREATE PARA QUE AL MOMENTO DE GENERAR UN INGRESO SE SELECCIONE EL TIPO DE INGREO YA SEA PARCIAL O COMPLETO 
    @api.model
    def create(self,values):
        res = super(Ingreso,self).create(values)
        for record in res:
            record.state='registrado'
            con=0
            for x in record.ingreso_detalle_ids:
                if x.state=='parcial':
                    con += 1
            if con>0:
                record.state1='parcial'
            if con==0:
                record.state1='completado'
        return res
    
    @api.onchange('tipo')
    def calcularFecha(self):
        if self.tipo == 'electronico':
            if self.fechaEmision:
                fe = self.fechaEmision
                anio=fe.year
                mes=fe.month
                d = (calendar.monthrange(anio,12))
                dia = d[1]
                nuevaFecha = str(anio)+"-"+str(12)+"-"+str(dia)
                self.fechaVencimiento = nuevaFecha
        else:
            self.fechaVencimiento = ""

    #SE CARGAN LAS ORDENES DE COMPRA DISPONIBLES CON EL FILTRO A SEGUN LOS ITEMS PARA INVENTARIOS:
    #53.08, 63.08, 73.08
    @api.onchange('id_ord_comp')
    def filtroOrdenCompra(self):
        lista = []
        lista_orden=[]
        lista_orden_comp=[]
        self.limpiar_datos()
        orden = self.env['com.orden'].search([])
        for x in orden:
            con=0
            for y in x.certificado_ids:
                codigo=y.certificado_id.presupuesto_id.item_id.codigo
                if codigo[:5]=='53.08' or codigo[:5]=='63.08' or codigo[:5]=='73.08':
                    con += 1
            ingresos_lis=self.env['inv.ing.ingreso'].search([('state1','=','completado'),('id_ord_comp','=',x.id)])
            if con==len(ingresos_lis):
                for x in ingresos_lis:
                    if x.id_ord_comp.id is not lista_orden_comp:
                        lista_orden_comp.append(x.id_ord_comp.id)
        for x in orden:
            for y in x.certificado_ids:
                codigo=y.certificado_id.presupuesto_id.item_id.codigo
                if codigo[:5]=='53.08' or codigo[:5]=='63.08' or codigo[:5]=='73.08':
                    if x.id is not lista:
                        lista_orden.append(x.id)
        lista=list(set(lista_orden) - set(lista_orden_comp))
        domain = []
        domain.append(('id','in',lista))
        return {'domain':{'id_ord_comp':domain}}
    
    #SE CREA UN FILTRO PARA MOSTRAR SOLO LAS ORDENES DE COMPRA QUE NO HAN SIDO INGRESADAS O QUE SE ESTAN 
    #INGRESANDO DE FORMA PARCIAL HASTA SER COMPLETADAS LAS MISMAS
    @api.onchange('id_ord_comp')
    def cargar_items(self):
        lista = []
        lista_item = []
        lista_orden = []
        self.limpiar_datos()
        for record in self:
            for y in record.id_ord_comp.certificado_ids:
                codigo=y.certificado_id.presupuesto_id.item_id.codigo
                if codigo[:5]=='53.08' or codigo[:5]=='63.08' or codigo[:5]=='73.08':
                    if codigo is not lista_item:
                        lista_item.append(codigo)
        if self.id_ord_comp:
            ingresos_lis=self.env['inv.ing.ingreso'].search([('state1','=','completado'),('id_ord_comp','=',self.id_ord_comp.id)])
            if ingresos_lis:
                for x in ingresos_lis:
                    codigo = x.item_id.codigo
                    if x.item_id.codigo is not lista_orden:
                        lista_orden.append(codigo)
        lista=list(set(lista_item) - set(lista_orden))
        domain = []
        domain.append(('codigo','in',lista))
        return {'domain':{'item_id':domain}}
    
    #SE CARGAN LOS DATOS DE LA ORDEN DE COMPRA EN BASE AL ITEM SELECCIONADO, QUE CORRESPONDE A INVENTARIOS: 53.08,63.08,73.08
    @api.onchange('item_id')
    def cargar_datos(self):
        self.fechaEmision = self.id_ord_comp.fecha
        self.proveedor = self.id_ord_comp.proveedor_adjudicado_id.proveedor_id.razon_social
        self.ruc = self.id_ord_comp.proveedor_adjudicado_id.proveedor_id.ruc
        self.descripcion_ka = self.id_ord_comp.descripcion
        enlace=None
        partida=None
        certificacion=None
        for record in self:
            for certificado in record.id_ord_comp.certificado_ids:
                presupuesto=certificado.certificado_id.presupuesto_id
                if presupuesto.item_id.id==self.item_id.id:
                    enlace=presupuesto.enlace_id.id
                    partida=presupuesto.partida_id
                    certificacion=certificado.certificacion_id.codigo
        if self.item_id:
            codigo = self.env['ges.cat.cue.plancuenta'].search([('item_debito_id','=',self.item_id.id),('enlace_id','=',enlace)])
            self.deonominacionCuenta = codigo.cuenta_id.descripcion
            self.cuenta = codigo.cuenta_id.codigo
            self.certificado_id = certificacion
            self.auxiliar1=partida.producto_institucional_id.id
            self.auxiliar2=partida.proyecto_id.id
            self.auxiliar3=partida.actividad_id.id

            dividir_codigo_partida=str(partida.codigo).split(' ') 
            codigo_aux1=dividir_codigo_partida[2]
            ultimos_cinco=dividir_codigo_partida[3]
            codigo_aux3=ultimos_cinco[-5:]
            self.auxiliar1_cod=codigo_aux1
            self.auxiliar2_cod=self.auxiliar2.codigo
            self.auxiliar3_cod=codigo_aux3

            self.auxiliar1_des=self.auxiliar1.descripcion
            self.auxiliar2_des=self.auxiliar2.descripcion_proyecto
            self.auxiliar3_des=self.auxiliar3.descripcion
        
            self.ingreso_detalle_ids=False
            self.subtotal = False
            self.subtotal_cero = False
            self.iva =False
            self.total_ingreso = False
            self.total = False
            result = []
            cantidad = 0
            for x in self.proveedor_orden_detalle_ids:
                items = x.producto_id.producto_item_ids
                for index,y in enumerate(items):
                    if items[index].id==self.item_id.id:
                        ingreso_parcial = self.env['inv.ing.ingreso'].search([('id_ord_comp','=',self.id_ord_comp.id),('item_id','=',self.item_id.id)])
                        sum_cantidad=0
                        detalle_parcial = None
                        if ingreso_parcial:
                            for i in ingreso_parcial:
                                detalle_parcial = self.env['inv.ing.ingresodetalle'].search([('ingreso_id','=',i.id)])
                                for detalle in detalle_parcial:
                                    if detalle.producto_id.codigo==x.producto_id.codigo:
                                        sum_cantidad+=detalle.cantidad
                        if len(ingreso_parcial)==0:
                            cantidad=x.cantidad
                        else:
                            cantidad=x.cantidad-sum_cantidad
                        if cantidad>0:
                            result.append((0,0,{'producto_id':x.producto_id,'cantidad':cantidad, 'valor_unitario':x.valor_unitario,
                            'iva':x.iva_id.descripcion}))
            self.ingreso_detalle_ids = result
   
    #SE CREA UN DOMINIO PARA SELECIONAR EL TIPO DE METODO KARDEX PUEDE SER FIFO PARA PRODUCTOS QUE TENGAN CADUDCIDAD,
    #LIFO O PROMEDIO PONDERADO PARA PRODUCTOS QUE NO TENGAN CADUCIDAD.
    @api.onchange('item_id')
    def validar_metod_kardex(self):
        domain=[]
        lista_metodo=[]
        bandera=False
        bandera_kardex=False
        for record in self:
            for producto in record.ingreso_detalle_ids:
                bandera=producto.producto_id.caducidad
                metodo_kardex=list(set(self.env['inv.kardex.kardex'].search([('producto_id','=',producto.producto_id.id)]).mapped('metodo_kardex')))
                if metodo_kardex:
                    bandera_kardex=True
                    if metodo_kardex is not lista_metodo:
                        lista_metodo.append(metodo_kardex[0])
                    domain.append(('descripcion','in',lista_metodo))
        if bandera_kardex==False:
            if bandera==True:
                lista_metodo.append('FIFO')
                domain.append(('descripcion','in',lista_metodo))
            else:
                lista_metodo.append('LIFO')
                lista_metodo.append('PROMEDIO PONDERADO')
                domain.append(('descripcion','in',lista_metodo))
        return {'domain':{'tipo_kardex':domain}}

    #SE FILTRA EL TIPO DE BODEGA DE ACUERDO AL GRUPO ES DECIR EL PRIMER DIGITO DEL ITMEN: 5 = ADMINISTRACION, 6 = PRODUCCION, 7 = INVERSION
    @api.onchange('item_id')
    def validarBodega(self):
        if self.item_id:
            item_numero=self.item_id.codigo
            self.bodega_id=False
            domain = []
            lista_bodega=[]
            if item_numero[0]==str(5):
                lista_bodega.append('administracion')
                domain.append(('naturaleza','in',lista_bodega))
            if item_numero[0]==str(7):
                lista_bodega.append('inversion')
                domain.append(('naturaleza','in',lista_bodega))
            if item_numero[0]==str(6):
                lista_bodega.append('produccion')
                domain.append(('naturaleza','in',lista_bodega))
            else:
                domain.append(('naturaleza','in',lista_bodega))
            return {'domain':{'bodega_id':domain}}


    @api.onchange('descripcion_orden')
    def _description_mayusculas(self):
        if self.descripcion_orden:
            self.descripcion_orden = str(self.descripcion_orden).upper()

    #SE VALIDA QUE LA FECHA DE EMISION NO SEA MAYOR A LA FECHA ACTUAL
    @api.onchange('fechaEmision')
    def validarFechaEmision(self):
        fecha_ingreso = datetime.now()
        fecha_emision = fields.Date.from_string(self.fechaEmision)
        fecha_ingreso = fields.Date.from_string(fecha_ingreso)
        if self.fechaEmision !=False:
            if fecha_emision>fecha_ingreso:
                self.fechaEmision=False
                return {
                        'warning': {
                        'title': 'FECHA EMISIÓN DE LA INFORMACIÓN TRIBUTARIA',
                        'message': 'LA FECHA DE EMISION NO DEBE SER MAYOR A LA FECHA ACTUAL'
                        }
                        }
    #SE VALIDA QUE LA FECHA DE VENCIMIENTO SEA MAYOR A LA FECHA ACTUAL 
    @api.onchange('fechaVencimiento')
    def validarFechaVencimiento(self):
        fecha_ingreso = datetime.now()
        fecha_vencimiento = fields.Date.from_string(self.fechaVencimiento)
        fecha_ingreso = fields.Date.from_string(fecha_ingreso)
        if self.fechaVencimiento !=False:
            if fecha_vencimiento<=fecha_ingreso:
                self.fechaVencimiento=False
                return {
                        'warning': {
                        'title': 'FECHA VENCIMIENTO DE LA INFORMACIÓN TRIBUTARIA',
                        'message': 'LA FECHA DE VENCIMIENTO DEBE SER MAYOR A LA FECHA ACTUAL'
                        }
                        }

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        res = super(Ingreso, self).fields_view_get(view_id=view_id,view_type=view_type,toolbar=toolbar,submenu=submenu)
        default_type = self.env.context.get('variable')
        doc = etree.XML(res['arch'])
        if default_type=='registrado':
            for t in doc.xpath("//"+view_type):
                t.attrib['edit'] = '0'
            res['arch'] = etree.tostring(doc)
        return res
    
    #SE CAMBIA EL ESTADO A REGISTRADO
    def regresar_registrado(self):
        self.state ='registrado'

    #SE CAMBIA EL ESTADO A SOLICITADO
    def cambiar_solicitado(self):
        self.state = 'solicitado'

    #SE CAMBIA EL ESTADO APROBADO, UNA VEZ APROBADO AL ORDEN DE INGRESO EN BASE AL METODO KARDEX SELECCIONADO
    #SE INGRESA EL PRODUCTO EN EL KARDEX
    def cambiar_aprobado(self):
        bandera=False
        if self.tipo_kardex.descripcion=='FIFO':
            self.metodo_kardex_ingreso(bandera)
        if self.tipo_kardex.descripcion=='LIFO':
            bandera=True
            self.metodo_kardex_ingreso(bandera)
        if self.tipo_kardex.descripcion=='PROMEDIO PONDERADO':
            self.met_kard_ing_promedio()
        self.state = 'aprobado'

    #SE REALIZA EL CALCULO DE LOS VALORES DE LA ORDEN DE INGRESO DE ACUERDO A LOS PRODUCTOS ASIGNADOS Y CADA UNA DE SUS CANTIDADES
    @api.onchange('ingreso_detalle_ids')
    def calcular_valores(self):
        if self.ingreso_detalle_ids:
            self.total_ingreso=sum([x.valor_total for x in self.ingreso_detalle_ids])
            letras=str(round(self.total_ingreso,2)).split('.')
            self.descripcion_letras = num2words(int(letras[0]), lang='es').title() + " CON "+ letras[1]+"/100"
            self.subtotal=sum([x.valor_total for x in self.ingreso_detalle_ids if x.iva=='12 %'])
            self.subtotal_cero=sum([x.valor_total for x in self.ingreso_detalle_ids if x.iva=='0 %'])
            self.iva = sum([x.sub_total for x in self.ingreso_detalle_ids])
            self.total = round((self.subtotal_cero + self.subtotal + self.iva),2)
    
    def limpiar_datos(self):
        for record in self:
            record.bodega_id=False
            record.item_id=False
            record.ingreso_detalle_ids=False
            #record.ruc=False
            #record.proveedor=False
            record.iva=False
            record.sub_total=False
            record.subtotal_cero=False
            record.subtotal=False
            record.total=False
            record.descripcion_letras=False
            record.descripcion_ka=False
            record.establecimiento=False
            record.perEmi=False
            record.numero=False
            record.numAutorizacion=False
            record.descripcion_orden=False
            record.tipo_kardex=False
            record.auxiliar1=False
            record.auxiliar2=False
            record.auxiliar3=False
            record.auxiliar1_des=False
            record.auxiliar2_des=False
            record.auxiliar3_des=False
            record.auxiliar1_cod=False
            record.auxiliar2_cod=False
            record.auxiliar3_cod=False
            record.deonominacionCuenta=False
            record.certificado_id=False
            record.total_ingreso=False
            record.cuenta=False
    
    #SI EL PRODUCTO TIENE CADUCIDAD EL SISTEMA OBLIGA AL USUARIO A QUE LE INGRESE UNA FECHA AL PRODUCTO EN CASO DE NO TENER CADUCIDAD ES OPCIONAL INGRESAR LA FECHA DE CADUCIDAD
    @api.constrains('ingreso_detalle_ids')
    def validar_caducidad(self):
        for record in self:
            for x in record.ingreso_detalle_ids:
                if x.producto_id:
                    if x.producto_id.caducidad==True:
                        if x.fecha_vencimiento==False:
                            raise ValidationError("EL PRODUCTO TIENE CADUCIDAD INGRESE LA FECHA DE VENCIMIENTO")

    # @api.onchange('establecimiento')
    # def validar_establecimiento(self):
    #     message = ''
    #     for record in self:
    #         if record.establecimiento:
    #             for x in record.establecimiento:
    #                 message = {
    #                     'type': 'ir.actions.client',
    #                     'tag': 'display_notification',
    #                     'params': {
    #                         'title': 'ADVERTENCIA!',
    #                         'message': 'TIENE PRODUCTOS SIN MODIFICAR',
    #                         'sticky': True,
    #                     }
    #                 }
    #             return message
    
    def notifi(self):
        message = {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                    'params': {
                        'title': 'ADVERTENCIA!',
                        'message': 'solo ',
                        'sticky': True,
                    }
                }
        return message

    @api.onchange('establecimiento')
    def check_estblecimiento(self):
        mens = False
        for record in self:
            if record.establecimiento:
                if not(re.match("[0-9]", record.establecimiento)):
                    mens=True
        if mens==True:
            raise ValidationError("EL CAMPO ESTABLECIMIENTO DEBE SER NUMERICO")
    
    @api.onchange('numero')
    def check_numero(self):
        mens = False
        for record in self:
            if record.numero:
                if not(re.match("[0-9]", record.numero)):
                    mens=True
        if mens==True:
            raise ValidationError("EL CAMPO NUMERO DEBE SER NUMERICO")

    @api.onchange('perEmi')
    def check_permiso(self):
        mens = False
        for record in self:
            if record.perEmi:
                if not(re.match("[0-9]", record.perEmi)):
                    mens=True
        if mens==True:
            raise ValidationError("EL CAMPO PUNTO. EMISION DEBE SER NUMERICO")

    @api.onchange('numAutorizacion')
    def check_num_autorizacion(self):
        mens = False
        for record in self:
            if record.numAutorizacion:
                if not(re.match("[0-9]", record.numAutorizacion)):
                    mens=True
        if mens==True:
            raise ValidationError("EL CAMPO NUMERO DE AUTORIZACION DEBE SER NUMERICO")



    cuenta = fields.Char('Cuenta',required=True, help='Cuenta')
    codigo = fields.Char('Numero de Ingreso', required=True, help='Numero de Ingreso',readonly=True, default=lambda self: compute_default_codigo(self, 6), size=6)
    fechaEmision = fields.Date('Fecha de Emision',required=True, help='Fecha de Emision')
    fechaVencimiento = fields.Date('Fecha de Vencimiento',required=True, help='Fecha de Vencimineto')
    fechaIngreso = fields.Char('Fecha de Ingreso', required=True, help='Fecha de Ingreso', readonly=True, default=lambda self: compute_default_fecha())
    ruc = fields.Char('RUC', required=True, size=13, help='RUC', store=True)
    proveedor = fields.Char('Proveedor', help='Proveedor')
    id_tip_comp = fields.Many2one('inv.ing.tipocomprobante','Tipo de comprobante', required=True, help='id Tipo Comprobante')
    id_ord_comp = fields.Many2one('com.orden','Orden de compra', required=True, help='Orden de Compra')
    total_ingreso = fields.Float('Total ingreso', help='Total ingreso',readonly=True)
    subtotal_cero = fields.Float('SUBTOTAL CERO', help='SUBTOTAL CERO', readonly=True, store=True)
    subtotal = fields.Float('Subtotal', help='SUBTOTAL', readonly=True, store=True)
    iva = fields.Float('iva', help='IVA', readonly=True, store=True)
    proveedor_orden_detalle_ids = fields.One2many(related='id_ord_comp.proveedor_adjudicado_id.proveedor_orden_detalle_ids')
    ingreso_detalle_ids = fields.One2many('inv.ing.ingresodetalle','ingreso_id')
    total = fields.Float('Total', help='Total', readonly = True)
    descripcion_letras = fields.Char('Total en Letras',required=True, help='Total en letras')
    descripcion_ka = fields.Char('Descripcion', help='Descripcion')
    bodega_id = fields.Many2one('inv.bod.centrogestor','Bodega', required=True, help='id centro gestor')
    establecimiento = fields.Char('Establecimiento',required=True, help='ESTADO', size=3)
    perEmi = fields.Char('Permiso de Emision',required=True, help='Permiso de Emision', size=3)
    numero = fields.Char('Número',required=True,size=13, help='Numero')
    numAutorizacion = fields.Char('NRO. AUTORIZACION',required=True, help='Numero de autorizacion')
    tipo = fields.Selection([('electronico','Electrónico'),('fisico', 'Físico')],'Tipo de Documento', default='fisico', required=True, help='Tipo de ingreso')
    certificado_id = fields.Char('CP', required = True)
    item_id = fields.Many2one('ges.cat.cue.item')
    deonominacionCuenta = fields.Char('Denominacion',required =True)
    analista_bodega = fields.Binary(string='ANALISTA DE BODEGA')
    jefe_bodega = fields.Binary(string='JEFE DE BODEGA')
    administrativo_bodega = fields.Binary(string='JEFE ADMINISTRATIVO')
    descripcion_orden = fields.Char('Descripcion bodega',required = True)
    tipo_kardex = fields.Many2one('inv.ing.tipokardex','TIPO KARDEX',required=True)
    
    auxiliar1=fields.Many2one('pre.pro.productoinstitucional')
    auxiliar2=fields.Many2one('pre.pro.proyecto')
    auxiliar3=fields.Many2one('pre.pro.actividad')
    auxiliar1_des=fields.Char('AUXILIAR1')
    auxiliar2_des=fields.Char('AUXILIAR2')
    auxiliar3_des=fields.Char('AUXILIAR3')
    auxiliar1_cod=fields.Char('AUXILIAR1')
    auxiliar2_cod=fields.Char('AUXILIAR2')
    auxiliar3_cod=fields.Char('AUXILIAR3')
    
    state = fields.Selection([('registrado','REGISTRADO'),('solicitado','SOLICITADO'),('aprobado','APROBADO')])
    state1 = fields.Selection([('generado','GENERADO'),('parcial','PARCIAL'),('completado','COMPLETADO')],default='generado')
    
class TipoComprobante(models.Model):
    _name = 'inv.ing.tipocomprobante'
    _description = 'Inventario - Tipo - Comprobante'
    #_rec_name = ''
    codigo= fields.Char('ID', required=True, help='ID',readonly=True, default=lambda self: compute_default_codigo(self, 2), size=2)
    tipo = fields.Char('Tipo de Comprobante', required=True, help='Tipo de Comprobante')
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.codigo) + ' ' + str(record.tipo)))
        return result

class TipoKardex(models.Model):
    _name = 'inv.ing.tipokardex'
    _description = 'Inventario - Tipo - Kardex'
    descripcion=fields.Char('DESCRIPCION')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id,str(record.descripcion)))
        return result

class IngresoDetalle(models.Model):
    _name = 'inv.ing.ingresodetalle'
    _description = 'Inventario - Ingreso - Detalle'

    currency_id = fields.Many2one('res.currency', "Currency")
    ingreso_id = fields.Many2one('inv.ing.ingreso')
    producto_id = fields.Many2one('prd.producto','PRODUCTO',required=True)
    lote_producto = fields.Char('LOTE')
    fecha_vencimiento = fields.Date('FECHA VENCIMIENTO',)
    cantidad = fields.Integer('CANTIDAD',required=True)
    valor_unitario = fields.Monetary('V.UNITARIO',required=True )
    iva = fields.Char('IVA',required=True)
    state = fields.Selection([('parcial','PARCIAL'),('completo','COMPLETO')],default='completo')

    #SE REALIZA VALIDACIONES PARA COMPROBAR QUE LAS CANTIDADES DE LA ORDEN DE INGRESO NO SUPEREN A LAS CANTIDADES DE LA ORDEN DE COMPRA
    #EN CASO DE QUE LOS VALORES SEAN MENORES A LA ORDEN DE COMPRA SE GENERARAN COMO INGRESOS PARCIALES, Y SE PODRA REALIZAR OTRO INGRESO DE SIMILARES CARACTERISTICAS
    #CON LA DIFERENCIA DE LAS CANTIDADES
       
    @api.onchange('cantidad')
    def validar_ingreso_parcial(self):
        ingreso_parcial = self.env['inv.ing.ingreso'].search([('id_ord_comp','=',self.ingreso_id.id_ord_comp.id),('item_id','=',self.ingreso_id.item_id.id)])
        detalles = None
        sum_cantidad = 0
        if ingreso_parcial:
            for i in ingreso_parcial:
                detalles = self.env['inv.ing.ingresodetalle'].search([('ingreso_id','=',i.id)])
                for detalle in detalles:
                    if detalle.producto_id.codigo==self.producto_id.codigo:
                       sum_cantidad+=detalle.cantidad    
            detalle_parcial = None
            for x in self.ingreso_id.proveedor_orden_detalle_ids:
                    detalle_parcial = self.env['inv.ing.ingresodetalle'].search([('ingreso_id','=',ingreso_parcial[-1].id)])
                    for detalle in detalle_parcial:
                        if detalle.producto_id.codigo==self.producto_id.codigo and x.producto_id.codigo == self.producto_id.codigo:
                            cantidad=x.cantidad-sum_cantidad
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
            for x in self.ingreso_id.proveedor_orden_detalle_ids:
                producto = x.producto_id.codigo
                if producto == self.producto_id.codigo:
                    if self.cantidad>x.cantidad:
                        self.cantidad=x.cantidad
                        return {
                                'warning': {
                                'title': 'CANTIDAD',
                                'message': 'NO PUEDE SUPERAR LA CANTIDAD DE LA ORDEN DE COMPRA'
                                }
                                }
                    if self.cantidad<x.cantidad:
                        self.state='parcial'

    @api.depends('cantidad')
    def calcular_cantidad(self):
        for record in self:
            record.valor_total=record.valor_unitario*record.cantidad
            if record.iva == '12 %':
                record.sub_total = round((0.12 * record.valor_total),2)
            else:
                record.sub_total = 0
    valor_total = fields.Monetary('V.TOTAL',required=True,compute=calcular_cantidad, store=True)
    sub_total = fields.Monetary('V.IVA')
            
    @api.onchange('fecha_vencimiento')
    def validarFechaVencimientoProd(self):
        fecha_ingreso = datetime.now()
        fecha_emision = fields.Date.from_string(self.fecha_vencimiento)
        fecha_ingreso = fields.Date.from_string(fecha_ingreso)
        if self.fecha_vencimiento !=False:
            if fecha_emision<fecha_ingreso:
                self.fecha_vencimiento=fecha_ingreso
                return {
                        'warning': {
                        'title': 'FECHA VENCIMIENTO DEL PRODUCTO',
                        'message': 'LA FECHA DE VENCIMIENTO DEBE SER MAYOR A LA FECHA ACTUAL'
                        }
                        }

class IngresoCompra(models.Model):
    _name = 'inv.ing.ingresocompra'
    _description = 'Inventario - Ingreso - Compra'
    ingreso_id=fields.Many2one('inv.ing.ingreso')
    orden_compra_id=fields.Many2one('com.orden')
    cantidad_orden=fields.Integer('cantidad')
    cantidad_ingreso=fields.Integer('cantidad')