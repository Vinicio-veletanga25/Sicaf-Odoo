# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
from odoo.exceptions import ValidationError,Warning
from datetime import datetime, date
import calendar
from lxml import etree

class Cuadre(models.Model):
    _name = 'inv.cua.cuadre'
    cuadre_cabecera_ids=fields.One2many('inv.cua.cuadrecabecera','cuadre_id',ondelete='cascade')
    state = fields.Selection([('base', 'BASE'),('finalizar','FINALIZADO'),('cuadre', 'CUADRE'),('actualizado','ACTUALIZADO'),('cuadre_definitivo','CUADRE DEFINITIVO')], default='base')
    state1 = fields.Selection([('guardado','GUARDADO'),('editando','EDITANDO')],default='guardado')
    mes_actual = fields.Char('Mes cuadre')
    respaldo_cuadre = fields.Binary('DOCUMENTO DE RESPALDO')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, str(record.mes_actual)))
        return result
    
    #obtiene al usuario conectado en ese momento debe cambiarse para filtrar por grupo 
    @api.depends('usuario_id')
    def obtener_usuario(self):
        self.usuario_id=self.env.user.id
    usuario_id=fields.Integer('usuario',compute=obtener_usuario,store=False)

    #CALCULA EL ULTIMO DIA QUE TIENE UN MES
    def calcular_ultimo_dia(self,dias,anio,mes):
        num_dias=calendar.monthrange(anio,mes)
        formato_fecha = "%d-%m-%Y"
        ultimo_dia_mes=(str(num_dias[1]-dias)+"-"+str(mes)+"-"+str(anio))
        f = datetime.strptime(ultimo_dia_mes,formato_fecha)
        dia = f.strftime('%A')
        return dia,f
    
    #METODO PARA VALIDAR LOS DIAS QUE SE VA HA PODER GENERAR EL CUADRE FISICO
    def validar_dias_habiles(self):
        bandera=False
        fecha = date.today()
        mes = 11
#        dia=self.calcular_dias(0,fecha.year,fecha.month)
        dia,f=self.calcular_ultimo_dia(0,fecha.year,fecha.month)
        if mes < 12:
        #if fecha.month < 12:
            if dia == 'Sunday' or dia == 'domingo':
                dia,f=self.calcular_ultimo_dia(2,fecha.year,fecha.month)
            if dia == 'Saturday' or dia=='sábado':
                dia,f=self.calcular_ultimo_dia(1,fecha.year,fecha.month)
            if (dia != 'Saturday' or dia != 'sábado' ) and (dia != 'Sunday' or dia != 'domingo'):
                bandera=True
        else:
            #CODIFICACION PARA EL CUADRE LOS DIAS DEL MES DE DICIEMBRE
            print('diciembre')
        return dia,f

    #METODO PARA HABILITAR LA EDICION EN LOS PRODUCTOS DEL CUADRE FISICO
    def editar(self):
        for record in self:
            for x in record.cuadre_cabecera_ids:
                x.state='editar'
            record.state1='editando'

        view_id=self.id
        view = { 
        'type': 'ir.actions.act_window',
        'name':'cuadre',
        'view_mode': 'form',
        'view_id': False,
        'view_type':'form',
        'res_model':'inv.cua.cuadre',
        'res_id': view_id,
        'nodestroy': False,
        'target': 'inline',
        'domain': '[]',
            }
        return view

    #METODO PARA GUARDAR LOS CAMBIOS EN LOS PRODUCTOS DEL CUADRE FISICO
    def guardar(self):
        for record in self:
            for x in record.cuadre_cabecera_ids:
                x.state='guardar'
            record.state1='guardado'
        view = {'type': 'ir.actions.client', 'tag': 'reload'}
        return view
        
    #METODO PARA FINALIZAR LA EDICION DEL CUADRE FISICO
    def finalizar(self):
        cuadre_id=self.env['inv.cua.cuadre'].search([('id','=',self.id)]).mapped('id')
        cuadre_cabecera_ids= self.env['inv.cua.cuadrecabecera'].search([('cuadre_id','=',cuadre_id)])
        no_modificados=0
        for x in cuadre_cabecera_ids:
            no_modificados=self.env['inv.cua.cuadrefisico'].search_count([('state','=','editar'),('cuadre_cabecera_id','=',x.id)])
        if no_modificados>0:
            message = {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'ADVERTENCIA!',
                    'message': 'TIENE PRODUCTOS SIN MODIFICAR',
                    'sticky': True,
                }
            }
            return message
        else:
            bandera=True
            for record in self:
                if record.respaldo_cuadre == False:
                    bandera=False
                    message = {
                            'type': 'ir.actions.client',
                            'tag': 'display_notification',
                            'params': {
                                'title': 'ADVERTENCIA!',
                                'message': 'DEBE SUBIR EL DOCUMENTO DE RESPALDE DEL CUADRE',
                                'sticky': True,
                            }
                        }
                    return message
            if bandera==True:
                self.state='finalizar'

    #METODO PARA VALIDAR CUANDO EL PERIODO DEL CUADRE ES MENSUAL DESCOMENTAR LA OPCION fecha_actual y dia_actual PARA ENTRAR EN FUNCIONAMIENTO
    #TAMBIEN SE DEBE COMENTAR LA LINEA dia_actual = 27
    def cuadre_mes(self):
        dias_habiles,fec=self.validar_dias_habiles()
        mydate = datetime.now()
        formato_fecha = "%d-%m-%Y"
        #fecha_actual = mydate.strftime(formato_fecha)
        fec = fec.strftime(formato_fecha)

        ultimo_dia = int(fec.split('-')[0])
        primer_dia = int(fec.split('-')[0])-5
        #dia_actual = int(fecha_actual.split('-')[0])
        
        #SOLO SIRVE PARA PRUEBAS QUE SE HAGAN FUERA DE LOS DIAS HABILES
        dia_actual = 27

        if (dia_actual>ultimo_dia) or (dia_actual<primer_dia):
            fecha_primero=(str(primer_dia)+"-"+str(fec.split('-')[1])+"-"+str(fec.split('-')[2]))
            f1 = datetime.strptime(fecha_primero,formato_fecha)
            fec1 = f1.strftime(formato_fecha)
            fechas_habiles=(fec1+' HASTA '+str(fec))
            return False,fechas_habiles
        else:
            return True,''

    #METODO PARA GENERAR EL CUADRE FISICO DE LOS PRODUCTOS EXISTENTES EN BODEGA
    def accion(self,user):
        periodo_activo = self.env['inv.cua.periodocuadref'].search([('state','=','activo')])
        if periodo_activo:
            perido_validacion = False
            if periodo_activo.periodo_cuadre=='mensual':
                bandera,fechas_habiles = self.cuadre_mes()
                print(bandera,fechas_habiles)
                if bandera==False:
                    return fechas_habiles
                else:
                    perido_validacion = True
            if periodo_activo.periodo_cuadre=='trimestral':
                print('trimestral')
            if periodo_activo.periodo_cuadre=='semestral':
                print('semestral')
            if periodo_activo.periodo_cuadre=='anual':
                print('anual')
            if perido_validacion==True:
                kardex = self.env['inv.kardex.kardex'].search([])
                mydate = datetime.now()
                fecha = mydate.strftime("%d-%m-%Y ") 
                mes_act=((mydate.strftime("%B")).upper()+" "+fecha)
                validar_mes=self.env['inv.cua.cuadre'].search([('mes_actual','like',mes_act.split(' ')[0]+'%')])
                if validar_mes:
                    return 'mes_invalido'
                else:
                    for record in self:
                        cuadre_id=self.env['inv.cua.cuadre'].create({'mes_actual':mes_act})
                        for index, x in enumerate(kardex):
                            cuenta_id = self.env['ges.cat.cue.cuenta'].search([('codigo','=',x.cuenta)])
                            cabecera_i = self.env['inv.cua.cuadrecabecera'].search([('bodega_id','=',x.bodega_id.id),('cuenta_id','=',cuenta_id.id),('auxiliar1','=',x.auxiliar1.id),('auxiliar2','=',x.auxiliar2.id),('auxiliar3','=',x.auxiliar3.id),('cuadre_id','=',cuadre_id.id)])
                            if cabecera_i.id == False:
                                cabecera = self.env['inv.cua.cuadrecabecera'].create({'bodega_id':x.bodega_id.id,'cuenta_id':cuenta_id.id,'auxiliar1':x.auxiliar1.id,'auxiliar2':x.auxiliar2.id,'auxiliar3':x.auxiliar3.id,'cuadre_id':cuadre_id.id,
                                'auxiliar1_cod':x.auxiliar1_cod,'auxiliar2_cod':x.auxiliar2_cod,'auxiliar3_cod':x.auxiliar3_cod,
                                'auxiliar1_des':x.auxiliar1_des,'auxiliar2_des':x.auxiliar2_des,'auxiliar3_des':x.auxiliar3_des})
                            kardex_detalle = kardex = self.env['inv.kardex.kardexdetalle'].search([('kardex_id','=',x.id)]) 
                            for y in kardex_detalle[-1]:
                                self.env['inv.cua.cuadrefisico'].create({'cuadre_cabecera_id':cabecera.id,'producto_id':x.producto_id.id,'cantidad_jefe':x.qBodega})
                    return 'cuadre_valido'
        else:
            return 'sin_periodo'
    
    #METODO PARA REALIZAR EL PRIMER CUADRE 
    def accion_cuadrar(self):
        if self.state=='finalizar':
            for record in self.cuadre_cabecera_ids:
                for x in record.cuadre_fisico_ids:
                    x.diferencia=x.cantidad_jefe-x.cantidad_bodeguero        
            self.state='cuadre'

    #METODO PARA ACTUALIZAR LOS PRODUCTOS
    def actualizar_productos(self):
        orden_pendiente = 0
        egreso_pendiente = 0 
        for x in self:
            for record in x.cuadre_cabecera_ids:
                result=[]
                kardex = None
                if record.auxiliar1:
                    kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', record.bodega_id.id),('cuenta', '=', record.cuenta_id.codigo),('auxiliar1','=',record.auxiliar1.id),('auxiliar3','=',record.auxiliar3.id)])
                if record.auxiliar2:
                    kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=',record.bodega_id.id),('cuenta', '=', record.cuenta_id.codigo),('auxiliar2','=',record.auxiliar2.id),('auxiliar3','=',record.auxiliar3.id)])
                if kardex:
                    for index,rec in enumerate(kardex):
                        actualizacion_cuadre=record.cuadre_fisico_ids[index]
                        for x in rec:   
                            diferencia=x.qBodega-actualizacion_cuadre.cantidad_bodeguero
                            actualizacion_cuadre.write({'producto_id':x.producto_id,'cantidad_jefe':x.qBodega,'diferencia':diferencia})
    
    #METODO PARA LA SEGUNDA OPORTUNIDAD PARA REALIZAR EL CUADRE
    def accion_cuadre_definitivo(self):
        orden_pendiente = 0
        egreso_pendiente = 0 
        for x in self:
            for record in x.cuadre_cabecera_ids:
                result=[]
                if record:
                    orden_pendiente += self.env['inv.ordenbodega.ordenbodega'].search_count([('bodega_id','=',record.bodega_id.id),('cuenta','=',record.cuenta_id.codigo),('auxiliar1','=',record.auxiliar1.id),('auxiliar2','=',record.auxiliar2.id),('auxiliar3','=',record.auxiliar3.id),('state','=','aprobado'),('state1','=','generado')])
                    egreso_pendiente = self.env['inv.egreso.egreso'].search_count([('bodega_id','=',record.bodega_id.id),('cuenta','=',record.cuenta_id.codigo),('auxiliar1','=',record.auxiliar1.id),('auxiliar3','=',record.auxiliar3.id),('state','=','registrado')])                
        if orden_pendiente > 0:
            return record.notificacion('TIENE ORDENES DE REQUERIMIENTO PENDIENTES')
        if orden_pendiente == 0:
            mens='Articulo 49.- Daño, perdida o destrucción de bienes e inventarios.- La maxima autoridad o su delegado, dispondra la reposición de bienes nuevos de similares o superiores caracteristicas; o, el pago del valor actual del mercado al Usuario Final o los terceros que de cualquier manera tenga acceso al bien cuando realicen as acciones de mantenimiento, reparación por requerimiento propio, salvo que se conozca o se compruebe la identidad de la persona causante de la afectaciòn al bien, sustentado en los respectivos informes tecnicos y démas documentos administrativos y/o judiciales.'
            if self.state=='cuadre':
                self.state='cuadre_definitivo'
                for record in self:
                    for x in record.cuadre_cabecera_ids:
                        for y in x.cuadre_fisico_ids:
                            if y.diferencia>0:
                                mensaje={
                                    'name': 'ADVERTENCIA',
                                    'type': 'ir.actions.act_window',
                                    'res_model': 'notificacion_articulo.wizard',
                                    "context": {'mensaje': mens,'opcion':'1'},
                                    'view_mode': 'form',
                                    'view_type': 'form',
                                    'target': 'new',
                                    }
                                return mensaje 
                            if y.diferencia<0:
                                mensaje={
                                    'name': 'ADVERTENCIA',
                                    'type': 'ir.actions.act_window',
                                    'res_model': 'notificacion_articulo.wizard',
                                    "context": {'mensaje': 'Existen sobrante','opcion':'1'},
                                    'view_mode': 'form',
                                    'view_type': 'form',
                                    'target': 'new',
                                    }
                                return mensaje 
    def generar_actas(self):
        lista = []
        acta_id=False
        for record in self:
            for x in record.cuadre_cabecera_ids:
                for y in x.cuadre_fisico_ids:
                    if y.diferencia>0:
                        if x.bodega_id.codigo not in lista:
                            acta_id=self.env['inv.cua.acta'].create({'bodeguero':'Karin Benzema','bodega':x.bodega_id.codigo})
                            lista.append(x.bodega_id.codigo)
                        self.env['inv.cua.actadetalle'].create({'acta_id':acta_id.id,'producto_codigo':y.producto_id.codigo,'cantidad':y.diferencia,'producto_descripcion':y.producto_id.descripcion})

class CuadreCabecera(models.Model):
    _name = 'inv.cua.cuadrecabecera'
    
    #GUARDA LA CANTIDAD MODIFICADA EN LOS PRODUCTOS
    def guardar(self):
        for record in self:
            for x in record.cuadre_fisico_ids:
                x.write({'cantidad_bodeguero':x.cantidad_bodeguero})
                x.state='guardar'
        
        view_id=self._context.get('id')
        view = { 
        'type': 'ir.actions.act_window',
        'name':'cuadre',
        'view_mode': 'form',
        'view_id': False,
        'view_type':'form',
        'res_model':'inv.cua.cuadre',
        'res_id': view_id,
        'nodestroy': False,
        'flags': {'form': {'action_buttons': True, 'options': {'mode': 'edit'}}},
        'target': 'inline',
        'domain': '[]',
            }
        return view
    
    @api.onchange('cuadre_fisico_ids')
    def act(self):
        valor = 0
        for record in self:
            for x in record.cuadre_fisico_ids:
                valor=x.cantidad_bodeguero
                x.cantidad_bodeguero=valor
    
    #SE GENERA LA VISTA EN FORMATO HTML PARA MOSTRAR LOS DATOS AL ENCARGADO DE REALIZAR EL CUADRE
    def get_cuadre_list_jefe(self):
        for record in self:
            if record.cuadre_fisico_ids:
                cua_det_dis = ""
                cua_dis = "<div><table style='width:100%;border:2px solid black'>"
                cua_dis += "<tr><th style='width:10%'>BODEGA</th><td colspan='11'>"+record.bodega_id.codigo+" "+record.bodega_id.Denominacion+"</td></tr>"+"""
                """+"<tr><th>CODIGO </th><td colspan='11'>"+record.cuenta_id.codigo+"</td></tr><tr><th>DETALLE</th><td colspan='11'>"+record.cuenta_id.descripcion+"</td></tr>"+"""
                """+"<tr><th>AUXILIAR 1</th><td colspan='11'>"+str(record.auxiliar1_cod)+" "+str(record.auxiliar1.descripcion)+"</td></tr>"+"<tr><th>AUXILIAR 2</th><td colspan='11'>"+str(record.auxiliar2_cod)+" "+str(record.auxiliar2.descripcion_proyecto)+"</td></tr>"+"""
                """+"<tr><th>AUXILIAR 3</th><td >"+str(record.auxiliar3_cod)+" "+str(record.auxiliar3.descripcion)+"</td><th>CANTIDAD SICAF</th><th>CANTIDAD BODEGA</th><th>DIFERENCIA</th></tr>"
                cua_det_dis = ""
                for cuadre_detalle in record.cuadre_fisico_ids:
                    cua_det_dis += "<tr><th>PRODUCTO</th><td>"+str(cuadre_detalle.producto_id.codigo)+str(cuadre_detalle.producto_id.descripcion)+"</td>"+"""
                    """+"<td style='width:15%'>"+str(cuadre_detalle.cantidad_jefe)+"<td style='width:15%'>"+str(cuadre_detalle.cantidad_bodeguero)+"""
                    """+"<td style='width:15%'>"+str(cuadre_detalle.diferencia)+"</td></tr>"
                cua_dis += cua_det_dis
                record.cuadre_cabecera_ids_tree_view = cua_dis + "</table></div>"

    #SE GENERA LA VISTA EN FORMATO HTML PARA MOSTRAR LOS DATOS A LA PERSONA ENCARGADA DE LA BODEGA
    def get_cuadre_list_bode(self):
        for record in self:
            if record.cuadre_fisico_ids:
                cua_det_dis = ""
                #border:2px solid black'
                cua_dis = "<div><table style='width:100%;border:2px solid black'>"
                cua_dis += "<tr><th style='width:10%'>BODEGA</th><td style='width:15%' colspan='6'>"+record.bodega_id.codigo+" "+record.bodega_id.Denominacion+"</td></tr>"+"""
                """+"<tr><th>CODIGO </th><td colspan='6'>"+record.cuenta_id.codigo+"</td></tr><tr><th>DETALLE</th><td colspan='6'>"+record.cuenta_id.descripcion+"</td></tr>"+"""
                """+"<tr><th>AUXILIAR 1</th><td colspan='6'>"+str(record.auxiliar1_cod)+" "+str(record.auxiliar1.descripcion)+"</td></tr>"+"<tr><th>AUXILIAR 2</th><td colspan='6'>"+str(record.auxiliar2_cod)+" "+str(record.auxiliar2.descripcion_proyecto)+"</td></tr>"+"""
                """+"<tr><th>AUXILIAR 3</th><td >"+str(record.auxiliar3_cod)+" "+str(record.auxiliar3.descripcion)+"</td><th>CANTIDAD BODEGA</th></tr>"
                cua_det_dis = ""
                for cuadre_detalle in record.cuadre_fisico_ids:
                    if cuadre_detalle.state=='guardar':
                        cua_det_dis += "<tr style='color:blue;'><th>PRODUCTO</th><td>"+str(cuadre_detalle.producto_id.codigo)+str(cuadre_detalle.producto_id.descripcion)+"</td>"+"""
                        """+"<td style='width:25%'>"+str(cuadre_detalle.cantidad_bodeguero)+"</td></tr>"
                    else:
                       cua_det_dis += "<tr><th>PRODUCTO</th><td>"+str(cuadre_detalle.producto_id.codigo)+str(cuadre_detalle.producto_id.descripcion)+"</td>"+"""
                        """+"<td style='width:25%'>"+str(cuadre_detalle.cantidad_bodeguero)+"</td></tr>"
                cua_dis += cua_det_dis
                record.cuadre_cabecera_ids_tree_view_b = cua_dis + "</table></div>"

    def act_produ_cuadre(self):
        result=[]
        kardex = None
        if self.auxiliar1:
            kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta_id.codigo),('auxiliar1','=',self.auxiliar1.id),('auxiliar3','=',self.auxiliar3.id)])
        if self.auxiliar2:
            kardex = self.env['inv.kardex.kardex'].search([('bodega_id', '=', self.bodega_id.id),('cuenta', '=', self.cuenta_id.codigo),('auxiliar2','=',self.auxiliar2.id),('auxiliar3','=',self.auxiliar3.id)])
        if kardex:
            for index,record in enumerate(kardex):
                actualizacion_cuadre=self.cuadre_fisico_ids[index]
                for x in record:   
                    diferencia=x.qBodega-actualizacion_cuadre.cantidad_bodeguero
                    actualizacion_cuadre.write({'producto_id':x.producto_id,'cantidad_jefe':x.qBodega,'diferencia':diferencia})
    
    def notificacion(self,mens):
        mensaje={
                'name': 'ADVERTENCIA',
                'type': 'ir.actions.act_window',
                'res_model': 'notificacion.wizard',
                "context": {'mensaje': mens},
                'view_mode': 'form',
                'view_type': 'form',
                'target': 'new',
                }
        return mensaje

    def accion_cuadrar(self):
        for record in self:
            for x in record.cuadre_fisico_ids:
                x.diferencia=x.cantidad_jefe-x.cantidad_bodeguero
        if self.state=='base':
            self.state='cuadre'

    def accion_cuadre_definitivo(self):
        mens='Articulo 49.- Daño, perdida o destrucción de bienes e inventarios.- La maxima autoridad o su delegado, dispondra la reposición de bienes nuevos de similares o superiores caracteristicas; o, el pago del valor actual del mercado al Usuario Final o los terceros que de cualquier manera tenga acceso al bien cuando realicen as acciones de mantenimiento, reparación por requerimiento propio, salvo que se conozca o se compruebe la identidad de la persona causante de la afectaciòn al bien, sustentado en los respectivos informes tecnicos y démas documentos administrativos y/o judiciales.'
        if self.state=='actualizado':
            self.state='cuadre_definitivo'
            values = []
            for record in self:
                for x in record.cuadre_fisico_ids:
                    if x.diferencia!=0:
                        mensaje={
                            'name': 'ADVERTENCIA',
                            'type': 'ir.actions.act_window',
                            'res_model': 'notificacion_articulo.wizard',
                            "context": {'mensaje': mens,'opcion':'1'},
                            'view_mode': 'form',
                            'view_type': 'form',
                            'target': 'new',
                            }
                        return mensaje
    
    cuadre_id = fields.Many2one('inv.cua.cuadre')
    bodega_id = fields.Many2one('inv.bod.centrogestor')
    cuenta_id = fields.Many2one('ges.cat.cue.cuenta', String='Cuenta', required=True)
    auxiliar1=fields.Many2one('pre.pro.productoinstitucional')
    auxiliar2=fields.Many2one('pre.pro.proyecto')
    auxiliar3=fields.Many2one('pre.pro.actividad')
    auxiliar1_des=fields.Char('AUXILIAR1')
    auxiliar2_des=fields.Char('AUXILIAR2')
    auxiliar3_des=fields.Char('AUXILIAR3')
    auxiliar1_cod=fields.Char('AUXILIAR1')
    auxiliar2_cod=fields.Char('AUXILIAR2')
    auxiliar3_cod=fields.Char('AUXILIAR3')
    cuadre_fisico_ids=fields.One2many('inv.cua.cuadrefisico','cuadre_cabecera_id',ondelete='cascade')
    cuadre_cabecera_ids_tree_view = fields.Html(compute='get_cuadre_list_jefe',string='Cuadre Fisico')
    cuadre_cabecera_ids_tree_view_b = fields.Html(compute='get_cuadre_list_bode',string='Cuadre Fisico')
    state = fields.Selection([('guardar','GUARDAR'),('editar','EDITAR')],default='guardar')

class CuadreFisico(models.Model):
    _name = 'inv.cua.cuadrefisico' 
    
    @api.depends('cantidad_bodeguero')
    def calcular_valor(self):
        self.cantidad_bodeguero=8
        
    cuadre_cabecera_id = fields.Many2one('inv.cua.cuadrecabecera')
    producto_id = fields.Many2one('prd.producto',help='PRODUCTO')
    cantidad_jefe = fields.Integer('CANTIDAD')
    cantidad_bodeguero =fields.Integer('CANTIDAD')
    diferencia = fields.Integer('DIFERENCIA')
    state = fields.Selection([('editar','EDITAR'),('guardar','GUARDADO')],default='editar')
    
class NotificacionWizard(models.TransientModel):
    _name = 'notificacion.wizard'
    mensaje = fields.Text('NOTA',readonly=True)

    @api.onchange('mensaje')    
    def mostrar_notificacion(self):
        mensaje = self.env.context.get('mensaje')
        self.mensaje=mensaje

class NotificacionWizardSelec(models.TransientModel):
    _name = 'notificacion_articulo.wizard'
    mensaje_notificacion = fields.Text('NOTA',roadonly=True)
    seleccion_devolucion = fields.Selection([('a','A REPONER'),('b','B PAGAR')])
    opcion = fields.Selection([('1','1'),('2','2')])

    @api.onchange('mensaje_notificacion')    
    def mostrar_notificacion(self):
        mensaje = self.env.context.get('mensaje')
        opcion = self.env.context.get('opcion')
        self.mensaje_notificacion=mensaje
        self.opcion=opcion

    def siguiente(self):
        mens='En base al Art. 49 del Reglamento General para la Administración, Utilización, Manejo y Control de los Bienes e Inventarios del Sector Público. Acepto.do'
        mensaje={
            'name': 'NOTA',
            'type': 'ir.actions.act_window',
            'res_model': 'notificacion_articulo.wizard',
            "context": {'mensaje': mens,'opcion':'2'},
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'new',
            }
        return mensaje

    def opcion_a(self):
        print('SELEECIONO LA A')
        #CODIFICACION EN EL MOMENTO QUE SELECCIONA LA OPCION A
        # acta={
        # 'name': 'ACTA',
        # 'type': 'ir.actions.act_window',
        # 'res_model': 'acta.wizard',
        # # "context": {'mensaje': mens,'opcion':'2'},
        # 'view_mode': 'form',
        # 'view_type': 'form',
        # 'target': 'new',
        # }
        # return acta

    def opcion_b(self):
        #CODIFICACION EN EL MOMENTO QUE SELECCIONA LA OPCION B
        print('SELECCIONO LA B')

class Acta(models.Model):
    _name = 'inv.cua.acta'
    #cedula = fields.Char('CEDULA')
    bodeguero = fields.Char('BODEGUERO')
    bodega = fields.Char('BODEGA')
    acta_detalle_ids = fields.One2many('inv.cua.actadetalle','acta_id')
    
class ActaDetalle(models.Model):
    _name = 'inv.cua.actadetalle'
    acta_id = fields.Many2one('inv.cua.acta')
    producto_codigo = fields.Char('CODIGO PRODUCTO')
    cantidad = fields.Integer('CANTIDAD')
    producto_descripcion = fields.Char('DESCRIPCION')


class PeriodoCuadreF(models.Model):
    _name = 'inv.cua.periodocuadref'
    _rec_name = 'periodo_cuadre'

    @api.model
    def create(self,values):
        res = super(PeriodoCuadreF,self).create(values)
        for record in res:
            record.state='activo'
            per_activo=self.env['inv.cua.periodocuadref'].search([['state','=','activo'],['id','!=',res.id]])
            if per_activo:
                per_activo.write({'state':'inactivo'})
        return res

    @api.depends('periodo_cuadre')
    def seleccione_periodo(self):
        for record in self:
            if record.periodo_cuadre:
                if record.periodo_cuadre=="mensual":
                    record.descripcion="SOLO SE PODRA REALIZAR EL CUADRE FISICO LOS ULTIMOS CICOS DIAS LABORABLES DEL MES"
                if record.periodo_cuadre=="trimestral":
                    record.descripcion="SOLO SE PODRA REALIZAR EL CUADRE FISICO LOS ULTIMOS CICOS DIAS LABORABLES DEL TERCER MES"
                if record.periodo_cuadre=="semestral":
                    record.descripcion="SOLO SE PODRA REALIZAR EL CUADRE FISICO LOS ULTIMOS CICOS DIAS LABORABLES DEL SEXTO MES"
                if record.periodo_cuadre=="anual":
                    record.descripcion="""REGLAMENTO GENERAL SUSTITUTIVO PARA LA ADMINISTRACIÓN, UTILIZACIÓN, MANEJO Y CONTROL DE LOS BIENES E INVENTARIOS DEL SECTOR PÚBLICO 
                                        """
            else:
                record.descripcion="SELECCIONE UN PERIODO PARA EL CUADRE FISICO"
    
    @api.depends('periodo_vigente')
    def numero_periodo(self):
        valor = 0
        for record in self:
            if record.periodo_vigente:
                if record.periodo_vigente.activo==True:
                    valor = self.env['inv.cua.periodocuadref'].search_count([('periodo_vigente','=',record.periodo_vigente.id)])
            record.num_periodo=valor

    @api.constrains('documento_cambio_periodo')
    def documento(self):
        for record in self:
            if record.num_periodo>1:
                if record.documento_cambio_periodo == False:
                    raise Warning('DEBE SUBIR UN HIPERTEXTO PARA REALIZAR EL CAMBIO DE PERIODO')
    
    @api.onchange('periodo_cuadre')
    def validar_perido_habil(self):
        for record in self:
            if record.periodo_cuadre:
                per_activo=self.env['inv.cua.periodocuadref'].search([('state','=','activo')])
                if record.periodo_cuadre == per_activo.periodo_cuadre:
                    record.periodo_cuadre=False
                    mess = {
                    'title': 'ADVERTENCIA!',
                    'type': 'info',
                    'message': 'NO SE PUEDE SELECCIONAR EL PERIDO ACTUAL',
                    'sticky':True
                        }
                    return {'warning': mess}
                else:
                    if per_activo.periodo_cuadre=='trimestral':
                        if record.periodo_cuadre=='mensual':
                            record.periodo_cuadre=False
                            mess = {
                                'title': 'ADVERTENCIA!',
                                'type': 'info',
                                'message': 'NO SE PUEDE SELECCIONAR UN PERDIO MENOR SOLO PUEDE CAMBIAR A SEMESTRAL O ANUAL',
                                'sticky':True
                                    }
                            return {'warning': mess}
                    if per_activo.periodo_cuadre=='semestral':
                        if record.periodo_cuadre=='mensual':
                            record.periodo_cuadre=False
                            mess = {
                                'title': 'ADVERTENCIA!',
                                'type': 'info',
                                'message': 'NO SE PUEDE SELECCIONAR UN PERDIO MENOR SOLO PUEDE CAMBIAR PERIODO ANUAL',
                                'sticky':True
                                    }
                            return {'warning': mess}
                        if record.periodo_cuadre=='trimestral':
                            record.periodo_cuadre=False
                            mess = {
                                'title': 'ADVERTENCIA!',
                                'type': 'info',
                                'message': 'NO SE PUEDE SELECCIONAR UN PERDIO MENOR SOLO PUEDE CAMBIAR PERIODO ANUAL',
                                'sticky':True
                                    }
                            return {'warning': mess}
                    if per_activo.periodo_cuadre=='anual':
                        record.periodo_cuadre=False
                        mess = {
                            'title': 'ADVERTENCIA!',
                            'type': 'info',
                            'message': 'NO SE PUEDE CAMBIAR EL PERIODO',
                            'sticky':True
                                }
                        return {'warning': mess}
                
                    
    periodo_vigente = fields.Many2one('pre.periodo',default=lambda self: self.env['pre.periodo'].search([('activo','=',True)]))
    state = fields.Selection([('inactivo','INACTIVO'),('activo','ACTIVO')],default='inactivo')
    periodo_cuadre = fields.Selection([('mensual','MENSUAL'),('trimestral','TRIMESTRAL'),('semestral','SEMESTRAL'),('anual','ANUAL')])
    documento_cambio_periodo = fields.Binary('HYPERTEXTO PARA CAMBIAR PERIODO')    
    descripcion = fields.Text('DESCRIPCION',compute=seleccione_periodo)
    num_periodo = fields.Integer('NUMERO',compute=numero_periodo,store=False)

class Sobrante(models.Model):
    _name = 'inv.cua.sobrante'
    sobrante_detalle_ids = fields.One2many('inv.cua.sobrantedetalle','sobrante_id')

class SobranteDetalle(models.Model):
    _name = 'inv.cua.sobrantedetalle'
    sobrante_id = fields.Many2one('inv.cua.sobrante')

