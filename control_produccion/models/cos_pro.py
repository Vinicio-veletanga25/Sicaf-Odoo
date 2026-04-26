# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models, exceptions
#from openerp.exceptions import except_orm
from odoo.exceptions import ValidationError


def compute_default_codigo(self, tam):
        listado = self.env[self._name].search([])
        numero = str(int(listado[-1].codigo if listado else '0') + 1)
        if int(numero)<99:
            return numero.zfill(tam)

class CentroCosto(models.Model):
    _name = 'cos.pro.centrocosto'
    _description = 'costo-produccion-centro costo'
    _rec_name = 'codigo'
    codigo = fields.Char('Codigo', required=True, size=2,readonly=True,default=lambda self: compute_default_codigo(self,2))
    descripcion = fields.Char('Descripcion',required=True, help='descripcion o nombre del centro de costo')
    tipo_producto = fields.Selection([('producto','PRODUCTO'),('servicio','SERVICIO')],'TIPO: ',default='producto')
    
    def name_get(self):
        result = []
        for record in self:
            name = record.codigo
            result.append((record.id,name+" "+record.descripcion))
        return result
        
    @api.onchange('descripcion')
    def _description_mayusculas(self):
        if self.descripcion:
            self.descripcion=str(self.descripcion).upper()

    
class LineaCentroCosto(models.Model):
    _name = 'cos.pro.lineacentrocosto'
    _description = 'costo-produccion-centrocosto-enlaceitemcosto-lineacosto'
    _rec_name = 'centro_costo_id'
    item_costo_id = fields.Many2one('cos.pro.enlaceitemcosto',string='Item de Costo')
    porcentaje = fields.Float('PORCENTAJE %', required=True)
    porcentaje_aux = fields.Float('Porcentaje aux',compute='_calcular_porcentaje',store=True)
    porcentaje_distribucion = fields.Float('PORCENTAJE DE DISTRIBUCION',digits=(10,2))

    def _obtener_centro_costo(self):
        centro_costo=self.env['cos.pro.centrocosto'].search([('codigo','like','%')])
        total_centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        contador=self._context.get('contador')
        if contador<=total_centro_costo:
            if total_centro_costo==0:
                raise ValidationError('DEBE CREAR MINIMO UN CENTRO DE COSTO')
            else:
                for y in centro_costo:
                    if int(y.codigo)==contador:
                        return self.env['cos.pro.centrocosto'].search([('codigo','=',y.codigo)])[0]
        else:
            raise ValidationError("NO HAY MAS CENTROS DE COSTO POR ENLAZAR")
    centro_costo_id = fields.Many2one('cos.pro.centrocosto', string = 'Centro Costo', required=True, default=_obtener_centro_costo)

    def _obtener_elemto_costo(self):
        item_id=self.env['ges.cat.cue.item'].search([('id','=',self._context.get('item_id'))])
        elemento=item_id.codigo
        if elemento==False:
            raise ValidationError('SELECCIONE UN ITEM DE GASTO')
        else:
            try:
                if elemento[:2]=='61':
                    return self.env['cos.pro.elementocosto'].search([('codigo','=','1')])[0]
                if elemento[:5]=='63.08':
                    return self.env['cos.pro.elementocosto'].search([('codigo','=','2')])[0]
                if elemento[:5]!='63.08':
                    return self.env['cos.pro.elementocosto'].search([('codigo','=','3')])[0]
                if elemento[:2]!='61':
                    return self.env['cos.pro.elementocosto'].search([('codigo','=','3')])[0]
            except Exception as identifier:
                print(identifier)
    elemento_costo_id = fields.Many2one('cos.pro.elementocosto', string='Elemento de Costo',required=True,default= _obtener_elemto_costo,help='Elmento de costo')
    
    def _get_valor_importe(self):
        valor_importe=self._context.get('valor_importe')
        return valor_importe
    valor_importe = fields.Float(default=_get_valor_importe)

    def _get_diferencia(self):
        diferencia=self._context.get('diferencia')
        return diferencia
    diferencia=fields.Float(default=_get_diferencia)
    
    @api.depends('porcentaje')
    def _calcular_porcentaje(self):
        for record in self:
            if record.porcentaje:
                record.porcentaje_aux=round((record.valor_importe*(record.porcentaje/100)),2)
                return True
    
    @api.onchange('porcentaje_aux','diferencia')
    def _get_porcentaje(self):
        for record in self:
            if record.diferencia!=0:
                record.porcentaje_distribucion=(record.porcentaje_aux+record.diferencia)
            else:
                record.porcentaje_distribucion=record.porcentaje_aux

    @api.onchange('porcentaje')
    def _validar_porcentaje(self):
        for record in self:
            if record.porcentaje<0:
                record.porcentaje=0.00
            if record.porcentaje>100:
                record.porcentaje=0.00

class EnlaceItemCosto(models.Model):
    _name = 'cos.pro.enlaceitemcosto'
    _description = 'costo-produccion-centrocosto-enlaceitemcosto'
    codigo = fields.Char('Codigo', required=True, size=2,readonly=False,default=lambda self: compute_default_codigo(self,2))
    item_id = fields.Many2one('ges.cat.cue.item', string = 'Item de gasto', required=True)
    valor_importe=fields.Float('VALOR IMPORTE',digits=(10,2),default=3333.33,readonly=True)
    linea_item_costo_ids = fields.One2many('cos.pro.lineacentrocosto','item_costo_id', string ='Centro Costo', required=True)
    
    @api.depends('linea_item_costo_ids')
    def _contador(self):
        centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        cont=1
        for record in self:
            for x in record.linea_item_costo_ids:
                cont += 1
            record.contador=cont
    contador=fields.Float(compute=_contador)
    
    @api.depends('linea_item_costo_ids')
    def contador_validar(self):
        centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        cont=centro_costo
        validar=0
        for record in self:
            for x in record.linea_item_costo_ids:
                cont -= 1
            record.contador_validar=cont
    contador_validar=fields.Float(compute=contador_validar, string='CENTROS DE COSTO POR ENLAZAR')
    
    def name_get(self):
        result = []
        for record in self:
            name = record.item_id.codigo
            result.append((record.id,name))
        return result
    diferencia = fields.Float('diferencia')
    
    @api.onchange('linea_item_costo_ids')
    def validar_total(self):
        centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        print('centro costo',centro_costo)
        if centro_costo>0:
            #aux=0
            #total_porcentaje=0
            cont=0
            for record in self:
                total_porcentaje=sum(linea_item_costo.porcentaje for linea_item_costo in record.linea_item_costo_ids)
                total_porcentaje_dis=sum(linea_item_costo.porcentaje_distribucion for linea_item_costo in record.linea_item_costo_ids)
                for x in record.linea_item_costo_ids:
                    #aux+=x.porcentaje
                    #total_porcentaje+=x.porcentaje_distribucion
                    cont += 1
                if cont==centro_costo:
                    if total_porcentaje==100:
                        if total_porcentaje_dis==record.valor_importe:
                            print('se puede guardar total')
                        else:
                            record.diferencia=round(record.valor_importe-total_porcentaje_dis,2)
                            #record.diferencia=aux_diferencia
                            x.porcentaje_distribucion=x.porcentaje_distribucion+record.diferencia
                            #raise ValidationError('NO SE PUEDE GUARDAR EXISTE UNA DIFERENCIA DE $ '+ str(diferencia) +' ENTRE EL VALOR DE IMPORTE Y LA DISTRIBUCION ENTRE LOS CENTROS DE COSTO' )
                    else:    
                        raise ValidationError('NO SE PUEDE GUARDAR PORCENTAJE ES DIFERENTE DE 100')
        else:
            raise ValidationError('DEBE CREAR MINIMO UN CENTRO DE COSTO')

    @api.constrains('item_id')
    def _check_total_cen_costo(self):
        total_centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        if self.contador_validar==total_centro_costo:
            raise ValidationError("AGREGUE UN REGISTRO")

    @api.constrains('linea_item_costo_ids')
    def _check_valor_guardar(self):
        total_centro_costo=self.env['cos.pro.centrocosto'].search_count([('codigo','like','%')])
        for record in self:
            if len(record.linea_item_costo_ids)==total_centro_costo:
                print('Se puede guardar')
            else:
                raise ValidationError("EXISTEN CENTROS DE COSTO SIN ENLAZAR")
            
class ElementoCosto(models.Model):
    _name = 'cos.pro.elementocosto'
    _description = 'costo-produccion-centro costo-elemento costo'
    _rec_name = 'descripcion'
    codigo = fields.Char('Codigo', required=True, size=2)
    siglas = fields.Char('Elemento Costo', required=True)
    descripcion = fields.Char('Descripcion', required=True)

class Producto(models.Model):
    _name = 'cos.pro.producto'
    _description = 'costo-produccion-producto'
    _rec_name = 'codigo'
    codigo = fields.Char('Codigo',required=True,readonly=True ,size=2,default=lambda self: compute_default_codigo(self,2))
    descripcion = fields.Char('Descripcion',required=True)
    precio = fields.Float('Precio',digits=(3,2))
    
    def name_get(self):
        result = []
        for record in self:
            name = record.codigo
            result.append((record.id,name+" "+record.descripcion))
        return result

    @api.onchange('descripcion')
    def _description_mayusculas(self):
        if self.descripcion:
            self.descripcion=str(self.descripcion).upper()

class Servicio(models.Model):
    _name = 'cos.pro.servicio'
    _description = 'costo-produccion-servicio'
    _rec_name = 'codigo'
    codigo = fields.Char('Codigo',required=True,readonly=True,size=2,default=lambda self: compute_default_codigo(self,2))
    descripcion = fields.Char('Descripcion',required=True)
    precio = fields.Float('Precio',digits=(3,2))
    
    def name_get(self):
        result = []
        for record in self:
            name = record.codigo
            result.append((record.id,name+" "+record.descripcion))
        return result
    
    @api.onchange('descripcion')
    def _description_mayusculas(self):
        if self.descripcion:
            self.descripcion=str(self.descripcion).upper()

#PARTE DEL MODELO PARA LOS PRODUCTOS 
class AnexoCostoProducto(models.Model):
    _name = 'cos.pro.anexocostoproducto'
    _description = 'anexo-centrocosto-producto'
    #_rec_name = ''
    centro_costo_id = fields.Many2one('cos.pro.centrocosto',string="Centro de costo",required=True)
    linea_anexo_producto_ids = fields.One2many('cos.pro.lineaanexoproducto','anexo_costo_producto_id',string='Anexo Costo Producto')
    
    def _validar_elemento_costo(self):
        linea_centro_costo=self.env['cos.pro.lineacentrocosto'].search([('id','like','%')])
        elemento_costo=self.env['cos.pro.elementocosto'].search_count([('id','like','%')])
        a=[]
        for x2 in linea_centro_costo:
            a.append(int(x2.elemento_costo_id))
        condiciones_emento_costo=(list(set(a)))
        if len(condiciones_emento_costo)!=elemento_costo:        
            raise ValidationError('NO CUMPLE CON LOS TRES ELEMENTOS DE COSTO MO, MP, CIF, REVISE LOS ITEMS ENLAZADOS A LOS CENTRO DE COSTOS')
    validar_elemento_costo=fields.Char(default=_validar_elemento_costo)
    
    
    @api.depends('linea_anexo_producto_ids')
    def _contador(self):
        cont=1
        for record in self:
            for x in record.linea_anexo_producto_ids:
                cont += 1
            record.contador=cont
    contador=fields.Float(compute=_contador)

    @api.onchange('linea_anexo_producto_ids')
    def _obtener_enlaces_item(self):
        total_centros_enlazados=self.env['cos.pro.enlaceitemcosto'].search_count([('codigo','like','%')])
        for record in self:
            contador=record.contador
            if contador<=total_centros_enlazados:
                if total_centros_enlazados==0:
                    raise ValidationError('NO HAY CENTROS DE COSTO ENLAZADOS A UN ITEM DE GASTO')

    @api.constrains('linea_anexo_producto_ids')
    def _check_valor_modificacion(self):
        total_centros_enlazados=self.env['cos.pro.enlaceitemcosto'].search_count([('codigo','like','%')])
        for record in self:
            if len(record.linea_anexo_producto_ids)==total_centros_enlazados:
                print('Se puede guardar')
            else:
                raise ValidationError("Existen centros de costo sin Item de gasto")
    

class LineaAnexoProducto(models.Model):
    _name = 'cos.pro.lineaanexoproducto'
    _description = 'linea-anexo-centrocosto-producto'
    #_rec_name =
    anexo_costo_producto_id = fields.Many2one('cos.pro.anexocostoproducto')
    linea_producto_ids = fields.One2many('cos.pro.lineaproducto','anexo_producto_id')

    def _obtener_enlace_item(self):
        enlace_item=self.env['cos.pro.enlaceitemcosto'].search([('id','like','%')])
        total_enlace_item=self.env['cos.pro.enlaceitemcosto'].search_count([('id','like','%')])
        contador=self._context.get('contador')
        if contador<=total_enlace_item:
            if total_enlace_item==0:
                raise ValidationError('NO HAY CENTROS DE COSTOS ENLAZADOS A UN ITEM DE GASTO')
            else:
                for y in enlace_item:
                    if int(y.codigo)==contador:
                        return self.env['cos.pro.enlaceitemcosto'].search([('codigo','=',y.codigo)])[0]
        else:
            raise ValidationError('NO HAY MAS CENTROS DE COSTO ENLAZADOS A UN ITEM DE GASTO')
    
    item_costo_id = fields.Many2one('cos.pro.enlaceitemcosto',default=_obtener_enlace_item,string="ITEM DE GASTO")

    @api.depends('linea_producto_ids')
    def contador(self):
        producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
        cont=1
        for record in self:
            for x in record.linea_producto_ids:
                cont += 1
            record.contador=cont
    contador=fields.Float(compute=contador)

    def _obtener_valor_centrocosto(self):
        centro_costo=self._context.get('centro_costo_id')
        return centro_costo
    centro=fields.Char('Centro',default=_obtener_valor_centrocosto)
    
    @api.depends('item_costo_id')
    def _calcular_valor_centrocosto(self):
        for record in self:
            centro_costo=self.env['cos.pro.lineacentrocosto'].search(['&',('centro_costo_id','=',int(record.centro)),('item_costo_id','=',record.item_costo_id.id)])
            record.valor=round((record.item_costo_id.valor_importe*(centro_costo.porcentaje/100)),2)
        return record.valor
    valor = fields.Float('Valor',compute=_calcular_valor_centrocosto)
    
    c = fields.Float('c')
    diferencia = fields.Float('diferencia')
    
    @api.onchange('linea_producto_ids')
    def _check_validacion_valor(self):
        total_producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
        if total_producto>0:
            for record in self:
                total_porcentaje=sum(linea_producto.porcentaje for linea_producto in record.linea_producto_ids)
                total=sum(linea_producto.porcentaje_distribucion for linea_producto in record.linea_producto_ids)
                total_producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
                total_pro_aux=0
                for x in record.linea_producto_ids:
                    total_pro_aux += 1
                if total_pro_aux==total_producto:
                    if record.valor==total:
                            print('se puede guardar')
                    else:
                        if 100 == total_porcentaje:
                            aux_diferencia=round(record.valor-total,2)
                            record.c=0
                            record.diferencia=0
                            for linea_producto in record.linea_producto_ids: 
                                record.c +=1
                                if total_producto==record.c:
                                    record.diferencia=aux_diferencia
                                    linea_producto.porcentaje_distribucion=linea_producto.porcentaje_distribucion+aux_diferencia
                        else:
                            raise ValidationError("No se puede guardar porcentaje es diferente de 100")
        else:
            raise ValidationError("DEBE CREAR MINIMO UN PRODUCTO")
            
    @api.constrains('linea_producto_ids')
    def _check_valor_modificacion(self):
        total_producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
        for record in self:
            if len(record.linea_producto_ids)==total_producto:
                print('Se puede guardar')
            else:
                raise ValidationError("Existen item de gasto con productos sin costear")

    
class LineaProducto(models.Model):
    _name = 'cos.pro.lineaproducto'
    _description = 'linea-anexo-centrocosto-linea-producto'
    #_rec_name =
    anexo_producto_id = fields.Many2one('cos.pro.lineaanexoproducto')
    porcentaje = fields.Float('Porcentaje')
    porcentaje_aux = fields.Float('Porcentaje aux',compute='_obtener_porce')
    porcentaje_distribucion = fields.Float('Porcentaje de distribucion',digits=(10,2))

    def _obtener_producto(self):
        producto=self.env['cos.pro.producto'].search([('codigo','like','%')])
        total_producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
        contador=self._context.get('contador')
        if contador<=total_producto:
            if total_producto==0:
                raise ValidationError('NO HAY PRODUCTOS DISPONIBLES')
            else:
                for y in producto:
                    if int(y.codigo)==contador:
                        return self.env['cos.pro.producto'].search([('codigo','=',y.codigo)])[0]
        else:
            raise ValidationError('NO HAY MAS PRODUCTOS')
    producto_id = fields.Many2one('cos.pro.producto',default=_obtener_producto, string="Producto")
    
    def _obtener_valor(self):
        valor=self._context.get('valor')
        return valor
    valor=fields.Float(default=_obtener_valor)

    def _get_diferencia(self):
        diferencia=self._context.get('diferencia')
        return diferencia
    diferencia=fields.Float(default=_get_diferencia)
    
    @api.depends('porcentaje')
    def _obtener_porce(self):
        for record in self:       
            record.porcentaje_aux=round((record.valor*(record.porcentaje/100)),2)
            return True

    @api.onchange('porcentaje_aux','diferencia')
    def _obtener_porcentaje(self):
        #total_producto=self.env['cos.pro.producto'].search_count([('codigo','like','%')])
        #cc=0
        for record in self:
            if record.diferencia!=0:
                record.porcentaje_distribucion=(record.porcentaje_aux+record.diferencia)
            else:
                record.porcentaje_distribucion=record.porcentaje_aux
        
    @api.onchange('porcentaje')
    def _validar_porcentaje(self):
        if self.porcentaje<0:
            self.porcentaje=0.00
        if self.porcentaje>100:
            self.porcentaje=0.00

#PARTE DEL MODELO DE SERVICIOS
#PARTE DEL MODELO PARA LOS PRODUCTOS 
class AnexoCostoServicio(models.Model):
    _name = 'cos.pro.anexocostoservicio'
    _description = 'anexo-centrocosto-servicio'
    #_rec_name = ''
    centro_costo_id = fields.Many2one('cos.pro.centrocosto',string="Centro de costo",required=True)
    linea_anexo_servicio_ids = fields.One2many('cos.pro.lineaanexoservicio','anexo_costo_servicio_id',string='Anexo Costo Servicio')
    
    def _validar_elemento_costo(self):
        linea_centro_costo=self.env['cos.pro.lineacentrocosto'].search([('id','like','%')])
        elemento_costo=self.env['cos.pro.elementocosto'].search_count([('id','like','%')])
        a=[]
        for x2 in linea_centro_costo:
            a.append(int(x2.elemento_costo_id))
        condiciones_emento_costo=(list(set(a)))
        if len(condiciones_emento_costo)!=elemento_costo:        
            raise ValidationError('NO CUMPLE CON LOS TRES ELEMENTOS DE COSTO MO, MP, CIF, REVISE LOS ITEMS ENLAZADOS A LOS CENTRO DE COSTOS')
    validar_elemento_costo=fields.Char(default=_validar_elemento_costo)
    
    
    @api.depends('linea_anexo_servicio_ids')
    def _contador(self):
        cont=1
        for record in self:
            for x in record.linea_anexo_servicio_ids:
                cont += 1
            record.contador=cont
    contador=fields.Float(compute=_contador)

    @api.onchange('linea_anexo_servicio_ids')
    def _obtener_enlaces_item(self):
        total_centros_enlazados=self.env['cos.pro.enlaceitemcosto'].search_count([('codigo','like','%')])
        for record in self:
            contador=record.contador
            if contador<=total_centros_enlazados:
                if total_centros_enlazados==0:
                    raise ValidationError('NO HAY CENTROS DE COSTO ENLAZADOS A UN ITEM DE GASTO')

    @api.constrains('linea_anexo_servicio_ids')
    def _check_valor_modificacion(self):
        total_centros_enlazados=self.env['cos.pro.enlaceitemcosto'].search_count([('codigo','like','%')])
        for record in self:
            if len(record.linea_anexo_servicio_ids)==total_centros_enlazados:
                print('')
            else:
                raise ValidationError("Existen centros de costo sin Item de gasto")
    

class LineaAnexoServicio(models.Model):
    _name = 'cos.pro.lineaanexoservicio'
    _description = 'linea-anexo-centrocosto-servicio'
    #_rec_name =
    anexo_costo_servicio_id = fields.Many2one('cos.pro.anexocostoservicio')
    linea_servicio_ids = fields.One2many('cos.pro.lineaservicio','anexo_servicio_id')

    def _obtener_enlace_item(self):
        enlace_item=self.env['cos.pro.enlaceitemcosto'].search([('id','like','%')])
        total_enlace_item=self.env['cos.pro.enlaceitemcosto'].search_count([('id','like','%')])
        contador=self._context.get('contador')
        if contador<=total_enlace_item:
            if total_enlace_item==0:
                raise ValidationError('NO HAY CENTROS DE COSTOS ENLAZADOS A UN ITEM DE GASTO')
            else:
                for y in enlace_item:
                    if int(y.codigo)==contador:
                        return self.env['cos.pro.enlaceitemcosto'].search([('codigo','=',y.codigo)])[0]
        else:
            raise ValidationError('NO HAY MAS CENTROS DE COSTO ENLAZADOS A UN ITEM DE GASTO')
    
    item_costo_id = fields.Many2one('cos.pro.enlaceitemcosto',default=_obtener_enlace_item,string="ITEM DE GASTO")

    @api.depends('linea_servicio_ids')
    def contador(self):
        servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
        cont=1
        for record in self:
            for x in record.linea_servicio_ids:
                cont += 1
            record.contador=cont
    contador=fields.Float(compute=contador)

    def _obtener_valor_centrocosto(self):
        centro_costo=self._context.get('centro_costo_id')
        return centro_costo
    centro=fields.Char('Centro',default=_obtener_valor_centrocosto)
    
    @api.depends('item_costo_id')
    def _calcular_valor_centrocosto(self):
        for record in self:
            centro_costo=self.env['cos.pro.lineacentrocosto'].search(['&',('centro_costo_id','=',int(record.centro)),('item_costo_id','=',record.item_costo_id.id)])
            record.valor=round((record.item_costo_id.valor_importe*(centro_costo.porcentaje/100)),2)
        return record.valor
    valor = fields.Float('Valor',compute=_calcular_valor_centrocosto)
    
    c = fields.Float('c')
    diferencia = fields.Float('diferencia')
    
    @api.onchange('linea_servicio_ids')
    def _check_validacion_valor(self):
        total_servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
        if total_servicio>0:
            for record in self:
                total_porcentaje=sum(linea_servicio.porcentaje for linea_servicio in record.linea_servicio_ids)
                total=sum(linea_servicio.porcentaje_distribucion for linea_servicio in record.linea_servicio_ids)
                total_servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
                total_pro_aux=0
                for x in record.linea_servicio_ids:
                    total_pro_aux += 1
                if total_pro_aux==total_servicio:
                    if record.valor==total:
                            print('se puede guardar')
                    else:
                        if 100 == total_porcentaje:
                            aux_diferencia=round(record.valor-total,2)
                            record.c=0
                            record.diferencia=0
                            for linea_servicio in record.linea_servicio_ids: 
                                record.c +=1
                                if total_servicio==record.c:
                                    record.diferencia=aux_diferencia
                                    linea_servicio.porcentaje_distribucion=linea_servicio.porcentaje_distribucion+aux_diferencia
                        else:
                            raise ValidationError("No se puede guardar porcentaje es diferente de 100")
        else:
            raise ValidationError("DEBE CREAR MINIMO UN PRODUCTO")
            
    @api.constrains('linea_servicio_ids')
    def _check_valor_modificacion(self):
        total_servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
        for record in self:
            if len(record.linea_servicio_ids)==total_servicio:
                print('Se puede guardar')
            else:
                raise ValidationError("Existen item de gasto con servicios sin costear")

    
class LineaServicio(models.Model):
    _name = 'cos.pro.lineaservicio'
    _description = 'linea-anexo-centrocosto-linea-servicio'
    #_rec_name =
    anexo_servicio_id = fields.Many2one('cos.pro.lineaanexoservicio')
    porcentaje = fields.Float('Porcentaje')
    porcentaje_aux = fields.Float('Porcentaje de aux',compute='_obtener_porce',store=True)
    porcentaje_distribucion = fields.Float('Porcentaje de distribucion')


    def _obtener_servicio(self):
        servicio=self.env['cos.pro.servicio'].search([('codigo','like','%')])
        total_servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
        contador=self._context.get('contador')
        if contador<=total_servicio:
            if total_servicio==0:
                raise ValidationError('NO HAY PRODUCTOS DISPONIBLES')
            else:
                for y in servicio:
                    if int(y.codigo)==contador:
                        return self.env['cos.pro.servicio'].search([('codigo','=',y.codigo)])[0]
        else:
            raise ValidationError('NO HAY MAS PRODUCTOS')
    servicio_id = fields.Many2one('cos.pro.servicio',default=_obtener_servicio, string="Servicio")
    
    def _obtener_valor(self):
        valor=self._context.get('valor')
        return valor
    valor=fields.Float(default=_obtener_valor)

    def _get_diferencia(self):
        diferencia=self._context.get('diferencia')
        return diferencia
    diferencia=fields.Float(default=_get_diferencia)
    
    @api.depends('porcentaje')
    def _obtener_porce(self):
        for record in self:       
            record.porcentaje_aux=round((record.valor*(record.porcentaje/100)),2)
            return True

    @api.onchange('porcentaje_aux','diferencia')
    def _obtener_porcentaje(self):
        total_servicio=self.env['cos.pro.servicio'].search_count([('codigo','like','%')])
        cc=0
        for record in self:
            if record.diferencia!=0:
                record.porcentaje_distribucion=(record.porcentaje_aux+record.diferencia)
            else:
                record.porcentaje_distribucion=record.porcentaje_aux
        
    @api.onchange('porcentaje')
    def _validar_porcentaje(self):
        if self.porcentaje<0:
            self.porcentaje=0.00
        if self.porcentaje>100:
            self.porcentaje=0.00