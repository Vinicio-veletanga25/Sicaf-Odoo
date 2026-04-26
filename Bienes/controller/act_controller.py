from ..models import act
from odoo import api
from odoo.exceptions import ValidationError
from datetime import date


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class act_controlador(act.Cabacera):
    @api.onchange('fecha_ingreso')
    def onchange_date(self):
        if self.fecha_comprobante:
            if self.fecha_ingreso < self.fecha_comprobante:
                self.fecha_ingreso = date.today()
                return {
                    'warning': {
                        'title': 'Fecha Icorrecta!',
                        'message': 'La fecha no puede ser menor a la fecha registrada de la compra del Bien <br> Se '
                                   'Ingresara la fecha Actual',
                        'type': 'notification'}
                }

    @api.onchange('tipo_herencia_item')
    def _change_herencia(self):
        if self.tipo_herencia_item:
            self.tipo_herencia = self.tipo_herencia_item

    @api.onchange('item_padre')
    def _change_item_padre(self):
        #self.valor_mostrar = 6
        a = self.item_padre
        if a:
            tipo = a.codigo
            res = tipo[0:3]
            if res in ['53.', '63.', '73.']:
                self.tipo_activo = 'BCA'
                self.depreciacion = 'N'
            elif res == '84.':
                self.depreciacion = 'S'
                self.tipo_activo = 'BLD'
            self.item_hijo = False
            self.item_padre = a
            self.tipo_herencia = '1'
            self.compra_id = False
            self.producto_id = False
            self.certificado_id = False

    @api.onchange('item_hijo')
    def _change_item_hijo(self):
        self.bienes_muebles_id, self.vehiculos_id, self.inmueble_id, self.animal_vivo_id, self.bosques_plantas_id, \
        self.pinacoteca_id, self.escultura_id, self.arqueologia_id, self.libros_colecciones_id = False, False, False, \
                                                                                                 False, False, False, \
                                                                                                 False, False, False
        if self.item_hijo:
            codigo = self.item_hijo.codigo

            if codigo in ['84.02.01', '84.03.01'] and self.depreciacion == 'S':
                self.depreciacion = 'N'

            # Vehiculos
            if codigo in ['84.01.05']:
                self.tipo_herencia = '2'
            # Inmuebles
            elif codigo in ['84.02.01', '84.02.02', '84.02.03', '84.03.01', '84.03.02']:
                self.tipo_herencia = '3'
            # Animales Vivos
            elif codigo in ['84.05.12', '53.15.12', '3.15.12', '73.15.12']:
                self.tipo_herencia = '4'
            # Bosques y Plantas
            elif codigo in ['84.05.13', '84.05.14', '84.05.15',
                            '53.15.14', '53.15.15',
                            '63.15.14', '63.15.15',
                            '73.15.14', '73.15.15']:
                self.tipo_herencia = '5'
            # Pinacoteca | Escultura | Arqueologia
            elif codigo in ['84.01.08', '53.14.08', '73.14.08']:
                self.tipo_herencia = '6'
            # Libros y Colecciones
            elif codigo in ['84.01.09', '53.14.09', '73.14.09']:
                self.tipo_herencia = '9'
            # Bienes
            else:
                self.tipo_herencia = '1'
            self.producto_id = False
            self.certificado_id = False
            self.cantidad = 0
            self.compra_id = False
            domain = [('certificado_ids.certificado_id.presupuesto_id.item_id.codigo', '=', codigo)]
            return {'domain': {'compra_id': domain}}

    @api.onchange('compra_id')
    def _change_compra(self):
        compra = self.compra_id
        if compra:
            self.fecha_comprobante = self.compra_id.fecha
            self.producto_id = False
            self.certificado_id = False
            self.cantidad = 0
            # hay de definir que tipo de comprobente
            self.tip_comprobante = 'F'

            lis_detalles = compra.proveedor_adjudicado_id.proveedor_orden_detalle_ids
            list_productos = []
            for produ in lis_detalles:
                list_productos.append(produ.producto_id)
            productos = []
            for l in list_productos:
                for it in l.producto_item_ids:
                    if it.codigo == self.item_hijo.codigo:
                        productos.append(l.codigo)

            domain = [('codigo', 'in', productos)]

            for l in self.compra_id.certificado_ids:
                if l.certificado_id.presupuesto_id.item_id == self.item_hijo:
                    self.certificado_id = l.certificado_id.id

            if not productos:
                mess = {
                    'title': 'NO HAY PRODUCTOS EN ESTA COMPRA',
                    'type': 'notification',
                    'message': 'La compra no cuenta con productos con este ITEM o sus productos ya fueron registrados'
                }
                return {'warning': mess, 'domain': {'producto_id': domain}}

            return {'domain': {'producto_id': domain}}

    @api.onchange('certificado_id')
    def _change_certificado(self):
        if self.certificado_id:
            self.bodega_id = False
            enlace = self.certificado_id.presupuesto_id.enlace_id
            item = self.certificado_id.presupuesto_id.item_id
            self.cuenta_contable = self.env['ges.cat.cue.plancuenta'].search(
                [('item_debito_id.codigo', '=', item.codigo), ('enlace_id.codigo', '=', enlace.codigo)]).cuenta_id

    @api.onchange('producto_id')
    def _change_producto(self):
        producto = self.producto_id
        codigo = str(producto.codigo)
        if codigo != 'False':
            compra = self.compra_id
            lit = compra.proveedor_adjudicado_id.proveedor_orden_detalle_ids
            for l in lit:
                if l.producto_id.codigo == producto.codigo:
                    # Sacamos todo para los calculos
                    self.producto_costo = l.valor_total
                    self.cantidad_compra = l.cantidad
                    com_db = self.env['act.cabacera'].search(
                        [('compra_id', '=', compra.id), ('producto_id', '=', producto.id)])
                    ingresado = 0
                    for com in com_db:
                        ingresado += com.cantidad
                    self.cantidad_ingresar = self.cantidad_compra - ingresado
                    self.cantidad = 0
                    # Valores Contables
                    self.valor_contable = self.producto_costo
                    self.valor_residual = self.valor_contable * 0.1
                    self.valor_libros = self.valor_contable - self.valor_dep_acumulada

    # Validaciones para la vista
    @api.onchange('bodega_id')
    def _change_bodega(self):
        self.tipo_respaldo_id = False
        self.clase_respaldo_id = False
        self.empleado_id = False

    @api.onchange('cantidad')
    def _change_cantidad(self):
        self.bodega_id = False
        if self.cantidad:
            if 0 < self.cantidad > self.cantidad_ingresar:
                self.cantidad = 0
                mess = {
                    'title': 'Cantidad Incorrecta!',
                    'type': 'notification',
                    'message': 'La cantidad debe ser mayor a <b>0</b> y menor a: <b>' + str(
                        self.cantidad_ingresar) + '</b>'
                }
                return {'warning': mess}
            else:
                self.forma_ingreso = 'M' if self.cantidad_ingresar > 1 else 'I'

    @api.onchange('empleado_id')
    def _change_empleado(self):
        self.valor_mostrar = 4
        self.vida_util_id = False
        if self.empleado_id:
            if self.depreciacion == 'N':
                self.valor_mostrar = 6
            else:
                self.valor_mostrar = 5

    @api.onchange('tip_comprobante')
    def _change_tip_comprobante(self):
        if self.tip_comprobante:
            if self.tip_comprobante != 'O':
                self.estado = 'B'

    @ api.onchange('clase_respaldo_id')
    def _change_clase_respaldo(self):
        self.empleado_id = False

    @api.onchange('tipo_respaldo_id')
    def _change_tipo_respaldo(self):
        self.clase_respaldo_id = False

    @api.onchange('org_ingreso')
    def _change_org_ingreso(self):
        if self.org_ingreso:
            if self.org_ingreso != 'C':
                self.fecha_u_depreciacion = self.compra_id.fecha

                # valor aculumado iagual a ceroa
                self.valor_dep_acumulada = 0

    @api.onchange('vida_util_id')
    def _change_vida_util(self):
        if self.vida_util_id:
            self.cambiar_num_vida = False
            self.valor_mostrar = 6
            if self.certificado_id.presupuesto_id.enlace_id.codigo == '43':
                self.vida_anios = self.vida_util_id.produccion
            else:
                self.vida_anios = self.vida_util_id.adm_proy_prog

    @api.onchange('cambiar_num_vida')
    def _change_cambiar_num_vida(self):
        if self.vida_util_id:
            if self.cambiar_num_vida:
                self.vida_anios = self.vida_util_id.adm_proy_prog

    @api.onchange('duplicacion_datos', 'bienes_muebles_id', 'vehiculos_id', 'inmueble_id', 'animal_vivo_id',
                  'bosques_plantas_id', 'pinacoteca_id', 'escultura_id', 'arqueologia_id', 'libros_colecciones_id')
    def _change_bienes_muebles(self):
        msj = ""
        if self.tipo_herencia == '1':
            for i, m in enumerate(self.bienes_muebles_id):
                m.dato_icorrecto = False
                if len(m.marca.strip()) < 2 or len(m.modelo.strip()) < 2 or len(m.serie.strip()) < 2 \
                        or len(m.color.strip()) < 4:
                    m.dato_icorrecto = True
            self.bienes_muebles_id = self.duplicacion_datos_val(self.bienes_muebles_id)
            self.bienes_muebles_id, msj = self.buscar_datos_inguales(self.bienes_muebles_id, 'serie')
            if msj != "":
                msj = "<br/>" + msj
        if self.tipo_herencia == '2':
            self.vehiculos_id = self.duplicacion_datos_val(self.vehiculos_id)
            self.vehiculos_id, msj = self.buscar_datos_inguales(self.vehiculos_id, 'serie')
            self.vehiculos_id, msj2 = self.buscar_datos_inguales(self.vehiculos_id, 'n_motor')
            self.vehiculos_id, msj3 = self.buscar_datos_inguales(self.vehiculos_id, 'placa')
            self.vehiculos_id, msj4 = self.buscar_datos_inguales(self.vehiculos_id, 'n_chasis')
            if msj != "" or msj2 != "" or msj3 != "" or msj4 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  " + msj3 + " <br/>  " + msj4 + "<br/> "
        if self.tipo_herencia == '3':
            for i, h in enumerate(self.inmueble_id):
                h.dato_icorrecto = False
                if len(h.identificacion.strip()) < 4 or len(h.caratesiticas_unicas.strip()) < 4 or len(
                        h.pro_reg_municipio.strip()) < 4 \
                        or len(h.clave_catastral.strip()) < 3 or len(h.num_predio.strip()) < 2 or h.valor_avaluo < 1 \
                        or len(h.anio_avaluo.strip()) < 4 or h.area_predio < 1 or h.area_contruccion < 1 or len(
                    h.num_escritura.strip()) < 4:
                    h.dato_icorrecto = True
            self.inmueble_id = self.duplicacion_datos_val(self.inmueble_id)
            self.inmueble_id, msj = self.buscar_datos_inguales(self.inmueble_id, 'identificacion')
            self.inmueble_id, msj2 = self.buscar_datos_inguales(self.inmueble_id, 'caratesiticas_unicas')
            self.inmueble_id, msj3 = self.buscar_datos_inguales(self.inmueble_id, 'num_predio')
            self.inmueble_id, msj4 = self.buscar_datos_inguales(self.inmueble_id, 'num_escritura')
            self.inmueble_id, msj5 = self.buscar_datos_inguales(self.inmueble_id, 'clave_catastral')
            if msj != "" or msj2 != "" or msj3 != "" or msj4 != "" or msj5 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  " + msj3 + " <br/>  " + msj4 + "<br/> " + msj5 + "<br/> "
        if self.tipo_herencia == '4':
            for b in self.animal_vivo_id:
                b.dato_icorrecto = False
                if b.identificacion == '-' or b.caratesiticas_unicas == '-' or b.num_arete == '-':
                    b.dato_icorrecto = True
            self.animal_vivo_id = self.duplicacion_datos_val(self.animal_vivo_id)
            self.animal_vivo_id, msj = self.buscar_datos_inguales(self.animal_vivo_id, 'identificacion')
            self.animal_vivo_id, msj2 = self.buscar_datos_inguales(self.animal_vivo_id, 'caratesiticas_unicas')
            self.animal_vivo_id, msj3 = self.buscar_datos_inguales(self.animal_vivo_id, 'num_arete')
            if msj != "" or msj2 != "" or msj3 != "":
                msj = "<br/> " + msj2 + "<br/>  " + msj3 + " <br/>  "
        if self.tipo_herencia == '5':
            self.bosques_plantas_id = self.duplicacion_datos_val(self.bosques_plantas_id)
            self.bosques_plantas_id, msj = self.buscar_datos_inguales(self.bosques_plantas_id, 'identificacion')
            self.bosques_plantas_id, msj2 = self.buscar_datos_inguales(self.bosques_plantas_id, 'caratesiticas_unicas')
            if msj != "" or msj2 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  "
        if self.tipo_herencia == '6':
            self.pinacoteca_id = self.duplicacion_datos_val(self.pinacoteca_id)
            self.pinacoteca_id, msj = self.buscar_datos_inguales(self.pinacoteca_id, 'serie')
            self.pinacoteca_id, msj2 = self.buscar_datos_inguales(self.pinacoteca_id, 'caratesiticas_unicas')
            if msj != "" or msj2 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  "
        if self.tipo_herencia == '7':
            self.escultura_id = self.duplicacion_datos_val(self.escultura_id)
            self.escultura_id, msj = self.buscar_datos_inguales(self.escultura_id, 'serie')
            self.escultura_id, msj2 = self.buscar_datos_inguales(self.escultura_id, 'caratesiticas_unicas')
            if msj != "" or msj2 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  "
        if self.tipo_herencia == '8':
            self.arqueologia_id = self.duplicacion_datos_val(self.arqueologia_id)
            self.arqueologia_id, msj = self.buscar_datos_inguales(self.arqueologia_id, 'serie')
            self.arqueologia_id, msj2 = self.buscar_datos_inguales(self.arqueologia_id, 'caratesiticas_unicas')
            if msj != "" or msj2 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  "
        if self.tipo_herencia == '9':
            self.libros_colecciones_id = self.duplicacion_datos_val(self.libros_colecciones_id)
            self.libros_colecciones_id, msj = self.buscar_datos_inguales(self.libros_colecciones_id, 'serie')
            self.libros_colecciones_id, msj2 = self.buscar_datos_inguales(self.libros_colecciones_id,
                                                                          'caratesiticas_unicas')
            if msj != "" or msj2 != "":
                msj = "<br/> " + msj + "<br/>  " + msj2 + " <br/>  "
        if msj != "":
            return {
                'warning': {
                    'title': 'Datso Duplicados!',
                    'message': 'Existe campos duplicados en <b>' + msj + '</b><br/> Verificar los campos marcados en rojo',
                    'type': 'notification'}
            }

    def duplicacion_datos_val(self, bien):
        if self.duplicacion_datos:
            if len(bien) >= self.cantidad:
                self.duplicacion_datos_catidad = True
                return bien
            else:
                self.duplicacion_datos_catidad = False
                return bien
        else:
            if len(bien) >= 1:
                self.duplicacion_datos_catidad = True
                return bien[0]
            else:
                self.duplicacion_datos_catidad = False
                return bien

    # Buscamos series iguales
    def buscar_datos_inguales(self, bienes, txt_buscar):
        if bienes:
            msj = False
            for i, m in enumerate(bienes):
                for j, mm in enumerate(bienes):
                    if m != mm and str(mm[txt_buscar]) not in ['NA', 'N/A']:
                        if str(m[txt_buscar]) == str(mm[txt_buscar]):
                            bienes[i]['dato_icorrecto'] = True
                            bienes[j]['dato_icorrecto'] = True
                            msj = True
            if msj:
                return bienes, txt_buscar
        return bienes, ""

    @api.onchange('repetir_datos')
    def _onchange_repetir_datos(self):
        if self.repetir_datos:
            if self.tipo_herencia == '1':
                aux = self.bienes_muebles_id[0]
                self.bienes_muebles_id = False
                result = [(0, 0, dict(serie=aux.serie, material_id=aux.material_id, marca=aux.marca, modelo=aux.modelo,
                                      color=aux.color, dimensiones=aux.dimensiones,
                                      dato_icorrecto=aux.dato_icorrecto))]
                for n in range(0, self.cantidad - 1):
                    result.append(
                        (0, 0, dict(serie='N/A', material_id=aux.material_id, marca=aux.marca, modelo=aux.modelo,
                                    color=aux.color, dimensiones=aux.dimensiones,
                                    dato_icorrecto=aux.dato_icorrecto)))
                self.bienes_muebles_id = result
            if self.tipo_herencia == '2':
                aux = self.vehiculos_id[0]
                result = [(0, 0, dict(serie=aux.serie, modelo=aux.modelo, marca=aux.marca,
                                      tipo_vehiculo_id=aux.tipo_vehiculo_id, clase_vehiculo_id=aux.clase_vehiculo_id,
                                      n_motor=aux.n_motor, n_chasis=aux.n_chasis, anio_fabricacion=aux.anio_fabricacion,
                                      placa=aux.placa,
                                      color_primerio=aux.color_primerio, color_secundario=aux.color_secundario,
                                      dato_icorrecto=aux.dato_icorrecto))]
                self.vehiculos_id = False
                for n in range(0, self.cantidad - 1):
                    result.append(
                        (0, 0, dict(serie='N/A', modelo=aux.modelo, marca=aux.marca,
                                    tipo_vehiculo_id=aux.tipo_vehiculo_id, clase_vehiculo_id=aux.clase_vehiculo_id,
                                    n_motor='-', n_chasis='-', anio_fabricacion=aux.anio_fabricacion, placa='-',
                                    color_primerio=aux.color_primerio, color_secundario=aux.color_secundario,
                                    dato_icorrecto=aux.dato_icorrecto)))
                self.vehiculos_id = result
            if self.tipo_herencia == '3':
                aux = self.inmueble_id[0]
                result = [(0, 0, dict(identificacion=aux.identificacion, caratesiticas_unicas=aux.caratesiticas_unicas,
                                      material_contruccion=aux.material_contruccion,
                                      pro_reg_municipio=aux.pro_reg_municipio, clave_catastral=aux.clave_catastral,
                                      num_predio=aux.num_predio, valor_avaluo=aux.valor_avaluo,
                                      anio_avaluo=aux.anio_avaluo, area_predio=aux.area_predio,
                                      area_contruccion=aux.area_contruccion, num_pisos=aux.num_pisos,
                                      num_escritura=aux.num_escritura, fecha_escritura=aux.fecha_escritura,
                                      notari=aux.notari, beneficiario=aux.beneficiario,
                                      fecha_contrato=aux.fecha_contrato, fecha_duracion=aux.fecha_duracion,
                                      canon_actua=aux.canon_actua, direccion_id=aux.direccion_id,
                                      dato_icorrecto=aux.dato_icorrecto))]
                self.inmueble_id = False
                for n in range(0, self.cantidad - 1):
                    result.append((0, 0,
                                  dict(identificacion="-", caratesiticas_unicas="-",
                                       material_contruccion=aux.material_contruccion,
                                       pro_reg_municipio=aux.pro_reg_municipio, clave_catastral="-",
                                       num_predio="-", valor_avaluo=aux.valor_avaluo,
                                       anio_avaluo=aux.anio_avaluo, area_predio=aux.area_predio,
                                       area_contruccion=aux.area_contruccion, num_pisos=aux.num_pisos,
                                       num_escritura="-", fecha_escritura=aux.fecha_escritura,
                                       notari=aux.notari, beneficiario=aux.beneficiario,
                                       fecha_contrato=aux.fecha_contrato, fecha_duracion=aux.fecha_duracion,
                                       canon_actua=aux.canon_actua, direccion_id=aux.direccion_id,
                                       dato_icorrecto=aux.dato_icorrecto)))
                self.inmueble_id = result
            if self.tipo_herencia == '4':
                aux = self.animal_vivo_id[0]
                result = [(0, 0, dict(identificacion=aux.identificacion, caratesiticas_unicas=aux.caratesiticas_unicas,
                                      raza=aux.raza, sexo=aux.sexo, fecha_nacimineto=aux.fecha_nacimineto,
                                      edad=aux.edad, peso=aux.peso, num_arete=aux.num_arete,
                                      cabecera=aux.cabecera, dato_icorrecto=aux.dato_icorrecto))]
                self.animal_vivo_id = False
                for n in range(0, self.cantidad - 1):
                    result.append(
                        (0, 0, dict(identificacion="-", caratesiticas_unicas="-",
                                      raza=aux.raza, sexo=aux.sexo, fecha_nacimineto=aux.fecha_nacimineto,
                                      edad=aux.edad, peso=aux.peso, num_arete="-",
                                      cabecera=aux.cabecera, dato_icorrecto=True)))
                self.animal_vivo_id = result

    def write(self, values):
        values.update({'duplicacion_datos_catidad': False})
        return super(act.Cabacera, self).write(values)

    @api.model
    def create(self, values):
        self.validar_herencia(values)
        if values['cantidad'] == 1:
            values['duplicacion_datos'] = False
            values['duplicacion_datos_catidad'] = False
            return super(act.Cabacera, self).create(values)
        else:
            cantidad = values['cantidad_compra']
            values['valor_contable'] = values['valor_contable'] / cantidad
            values['valor_residual'] = values['valor_residual'] / cantidad
            values['valor_libros'] = values['valor_libros'] / cantidad
            # valor acomulado
            values['forma_ingreso'] = 'I'
            tipo = values['tipo_herencia']
            if tipo == '1':
                res = self.ingreso_bienes(values, 'bienes_muebles_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '2':
                res = self.ingreso_bienes(values, 'vehiculos_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '3':
                res = self.ingreso_bienes(values, 'inmueble_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '4':
                res = self.ingreso_bienes(values, 'animal_vivo_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '5':
                res = self.ingreso_bienes(values, 'bosques_plantas_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '6':
                res = self.ingreso_bienes(values, 'pinacoteca_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '7':
                res = self.ingreso_bienes(values, 'escultura_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '8':
                res = self.ingreso_bienes(values, 'arqueologia_id')
                return super(act.Cabacera, self).create(res)
            if tipo == '9':
                res = self.ingreso_bienes(values, 'libros_colecciones_id')
                return super(act.Cabacera, self).create(res)

    def ingreso_bienes(self, values, tipo_bien):
        bienes = values[tipo_bien]
        if not values['duplicacion_datos']:
            can = values['cantidad']
            for n in range(can):
                values['cantidad'] = 1
                values['codigo'] = compute_default_codigo(self, 5)
                self.env['act.cabacera'].create(values)
                if n == can - 2:
                    values['codigo'] = compute_default_codigo(self, 5)
                    values[tipo_bien] = [bienes[-1]]
                    return values
        else:
            for i, b in enumerate(bienes):
                values['cantidad'] = 1
                values['codigo'] = compute_default_codigo(self, 5)
                values[tipo_bien] = [b]
                self.env['act.cabacera'].create(values)
                if i == (len(bienes) - 2):
                    values['codigo'] = compute_default_codigo(self, 5)
                    values[tipo_bien] = [bienes[-1]]
                    return values

    def validar_herencia(self, values):
        tipo = values['tipo_herencia']
        if tipo == '1' and values.get('bienes_muebles_id') == None:
            raise ValidationError("Necesita ingresar Bienes muebles")
        if tipo == '2' and values.get('vehiculos_id') == None:
            raise ValidationError("Necesita ingresar Vehículo")
        if tipo == '3' and values.get('inmueble_id') == None:
            raise ValidationError("Necesita ingresar Inmuebles")
        if tipo == '4' and values.get('animal_vivo_id') == None:
            raise ValidationError("Necesita ingresar Animales Vivos")
        if tipo == '5' and values.get('bosques_plantas_id') == None:
            raise ValidationError("Necesita ingresar Bosques Plantas")
        if tipo == '6' and values.get('pinacoteca_id') == None:
            raise ValidationError("Necesita ingresar Pinacoteca")
        if tipo == '7' and values.get('escultura_id') == None:
            raise ValidationError("Necesita ingresar Esculturas")
        if tipo == '8' and values.get('arqueologia_id') == None:
            raise ValidationError("Necesita ingresar Arqueologia")
        if tipo == '9' and values.get('libros_colecciones_id') == None:
            raise ValidationError("Necesita ingresar Libros y Colecciones")

        self.validar_numer_error(values, False)

    def buscar_datos_erroneso(self, bienes, editar):
        if not editar:
            for b in bienes:
                if b[2]['dato_icorrecto']:
                    raise ValidationError("Corregir los Bienes Marcados en ROJO")
        else:
            for b in bienes:
                if b.dato_icorrecto:
                    raise ValidationError("Corregir los Bienes Marcados en ROJO")

    def validar_numer_error(self, values, editar):
        tipo = values['tipo_herencia']
        dup = values['duplicacion_datos']
        can = values['cantidad']
        if dup and tipo == '1' and len(values['bienes_muebles_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Bienes muebles")
        elif dup and tipo == '1' and len(values['bienes_muebles_id']) >= can:
            self.buscar_datos_erroneso(values['bienes_muebles_id'], editar)
        elif not dup and tipo == '1':
            self.buscar_datos_erroneso(values['bienes_muebles_id'], editar)

        if dup and tipo == '2' and len(values['vehiculos_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Vehículo")
        elif dup and tipo == '2' and len(values['vehiculos_id']) >= can:
            self.buscar_datos_erroneso(values['vehiculos_id'], editar)
        elif not dup and tipo == '2':
            self.buscar_datos_erroneso(values['vehiculos_id'], editar)

        if dup and tipo == '3' and len(values['inmueble_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Inmuebles")
        elif dup and tipo == '3' and len(values['inmueble_id']) >= can:
            self.buscar_datos_erroneso(values['inmueble_id'], editar)
        elif not dup and tipo == '3':
            self.buscar_datos_erroneso(values['inmueble_id'], editar)

        if dup and tipo == '4' and len(values['animal_vivo_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Animales Vivos")
        elif dup and tipo == '4' and len(values['animal_vivo_id']) >= can:
            self.buscar_datos_erroneso(values['animal_vivo_id'], editar)
        elif not dup and tipo == '4':
            self.buscar_datos_erroneso(values['animal_vivo_id'], editar)

        if dup and tipo == '5' and len(values['bosques_plantas_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Bosques Plantas")
        elif dup and tipo == '5' and len(values['bosques_plantas_id']) >= can:
            self.buscar_datos_erroneso(values['bosques_plantas_id'], editar)
        elif not dup and tipo == '5':
            self.buscar_datos_erroneso(values['bosques_plantas_id'], editar)

        if dup and tipo == '6' and len(values['pinacoteca_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Pinacotecas")
        elif dup and tipo == '6' and len(values['pinacoteca_id']) >= can:
            self.buscar_datos_erroneso(values['pinacoteca_id'], editar)
        elif not dup and tipo == '6':
            self.buscar_datos_erroneso(values['pinacoteca_id'], editar)

        if dup and tipo == '7' and len(values['escultura_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Esculturas")
        elif dup and tipo == '7' and len(values['escultura_id']) >= can:
            self.buscar_datos_erroneso(values['escultura_id'], editar)
        elif not dup and tipo == '7':
            self.buscar_datos_erroneso(values['escultura_id'], editar)

        if dup and tipo == '8' and len(values['arqueologia_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Arqueologias")
        elif dup and tipo == '8' and len(values['arqueologia_id']) >= can:
            self.buscar_datos_erroneso(values['arqueologia_id'], editar)
        elif not dup and tipo == '8':
            self.buscar_datos_erroneso(values['arqueologia_id'], editar)

        if dup and tipo == '9' and len(values['libros_colecciones_id']) < can:
            raise ValidationError("Necesita ingresar " + str(can) + " Libros y Colecciones")
        elif dup and tipo == '9' and len(values['libros_colecciones_id']) >= can:
            self.buscar_datos_erroneso(values['libros_colecciones_id'], editar)
        elif not dup and tipo == '9':
            self.buscar_datos_erroneso(values['libros_colecciones_id'], editar)
