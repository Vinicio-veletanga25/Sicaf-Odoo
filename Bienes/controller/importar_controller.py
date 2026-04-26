from ..models import act
from pandas import *
import base64
from odoo import api
import re
from odoo.exceptions import ValidationError


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


def default_codigo_name(self, _name, tam):
    listado = self.env[_name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class importar_controlador(act.Importar):

    @api.onchange('archivo')
    def _onchange_archivo(self):

        if self.archivo:
            self.logs_validaciones = False
            self.lista_validaciones = []
            tipo = self.tipo_ingresar
            f = open("mca_temp.xlsx", "wb")
            f.write(base64.decodestring(self.archivo))
            xls = ExcelFile('mca_temp.xlsx')
            df = xls.parse(xls.sheet_names[0])
            self.validar_head(list(df.columns), tipo)
            if not self.head:
                df = xls.parse(xls.sheet_names[0], dtype={'Nº Cédula /No. Pasaporte': str,
                                                          'Código Actual': str
                                                          }
                               ).dropna(subset=['Tipo de Bienes'])
                for index, row in df.iterrows():
                    self.generar_cabecera(row, index + 2, tipo)
            self.logs_validaciones = self.lista_validaciones

    def agregar_log_validacion(self, mensaje, tipo="W"):
        self.lista_validaciones.append((0, 0, {'tipo': tipo, 'descripcion': mensaje}))
        self.archivo = False

    def agregar_log_validacion_values(self, mensaje, tipo="W"):
        self.lista_validaciones.append((0, 0, {'tipo': tipo, 'descripcion': mensaje}))
        self.archivo = False
        return False

    def guardar_bd(self):
        if self.archivo:
            aux = self.archivo
            self.logs_validaciones = False

            tipo = self.tipo_ingresar
            xls = ExcelFile('mca_temp.xlsx')
            df = xls.parse(xls.sheet_names[0], dtype={'Nº Cédula /No. Pasaporte': str,
                                                      'Código Actual': str
                                                      }
                           ).dropna(subset=['Tipo de Bienes'])
            count = 0;
            for index, row in df.iterrows():
                self.env['act.cabacera'].create(self.generar_cabecera(row, index + 2, tipo))
                count += 1
            self.guardado = True
            self.archivo = aux

    def listo_db(self):
        self.search([('id', '=', self.id)]).unlink()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Bienes',
            'res_model': 'act.cabacera',
            'view_mode': 'tree,form',
        }

    def reaload_pg(self):
        context = {'tipo_ingresar': self.tipo_ingresar,
                   'bodega_id': self.bodega_id.id}
        return {
            'type': 'ir.actions.act_window',
            'name': 'Bienes',
            'res_model': 'act.importar',
            'view_mode': 'form',
            'target': 'main',
            'context': context
        }

    def validar_tipo_activo(self, row, index):
        if str(row['Activo Fijo (BLD) o Control Administrativo (BCA)']) not in ['NaN', 'nan'] and len(
                str(row['Activo Fijo (BLD) o Control Administrativo (BCA)']).strip()) > 0:
            return row['Activo Fijo (BLD) o Control Administrativo (BCA)']
        return self.agregar_log_validacion_values("Existe un campo vacío en la fila: " + str(index) +
                                                  " y columna: Activo Fijo (BLD) o Control Administrativo (BCA)")

    def validar_fecha_ingreso(self, row, index):
        if str(row['Fecha de ingreso del Bien de Larga Duración']) not in ['NaN', 'nan'] and len(
                str(row['Fecha de ingreso del Bien de Larga Duración']).strip()) > 0:
            try:
                return row['Fecha de ingreso del Bien de Larga Duración'].date()
            except:
                return self.agregar_log_validacion_values("Fecha Incorrecta en la fila: " + str(
                    index) + " y columna: Fecha de ingreso del Bien de Larga Duración")
        return self.agregar_log_validacion_values("Existe un campo vacío en la fila: " + str(
            index) + " y columna: Fecha de ingreso del Bien de Larga Duración")

    def validar_forma_ingreso(self, row, index):
        if str(row['Forma de Ingreso del Bien']) not in ['NaN', 'nan'] and len(
                str(row['Forma de Ingreso del Bien']).strip()) > 0:
            if str((row['Forma de Ingreso del Bien'])) == "Individual":
                return "I"
            return "M"
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Forma de Ingreso del Bien'")

    def validar_codigo_bien_padre(self, row, index):
        if str(row['Código del Bien Padre']) not in ['NaN', 'nan']:
            return str(row['Código del Bien Padre'])
        return ""

    def valida_producto(self, row, index):
        if str(row['Identificador']) not in ['NaN', 'nan'] and len(str(row['Identificador']).strip()) > 0:
            res = self.env['prd.producto'].search([('codigo', '=', int(row['Identificador']))])
            if res:
                return res.id
            return self.agregar_log_validacion_values("Error en la fila: " + str(index) + " y columna: Identificador ")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Identificador")

    def validar_descripcion(self, row, index):
        if str(row['Descripción / Características del Bien']) not in ['NaN', 'nan']:
            return str(row['Descripción / Características del Bien'])
        return False

    def validar_comprobante(self, row, index):
        if str(row['Tipo de Comprobante']) not in ['NaN', 'nan'] and len(str(row['Tipo de Comprobante']).strip()) > 0:
            if row['Tipo de Comprobante'] == '1-Factura':
                return 'F'
            if row['Tipo de Comprobante'] == '2-Nota de Venta':
                return 'NV'
            if row['Tipo de Comprobante'] == '3-Liquidacion de Compras':
                return 'LC'
            if row['Tipo de Comprobante'] == '4-Otros':
                return 'O'
            return self.agregar_log_validacion_values(
                "Dato Incorrecto en la fila: " + str(index) + " y columna: Tipo de Comprobante")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Tipo de Comprobante")

    def validar_cantidad(self, row, index):
        if str(row['Cantidad']) not in ['NaN', 'nan'] and len(str(row['Cantidad']).strip()) > 0:
            try:
                return int(row['Cantidad'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Cantidad")

        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Cantidad")

    def validar_fecha_comprobante(self, row, index):
        if str(row['Fecha del Comprobante']) not in ['NaN', 'nan'] and len(
                str(row['Fecha del Comprobante']).strip()) > 0:
            try:
                return row['Fecha del Comprobante'].date()
            except:
                return self.agregar_log_validacion_values(
                    "Fecha Incorrecta en la fila: " + str(index) + " y columna: Fecha del Comprobante")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Fecha del Comprobante")

    def validar_codigo_actual(self, row, index):
        if str(row['Código Actual']) not in ['NaN', 'nan'] and len(str(row['Código Actual']).strip()) > 0:
            return row['Código Actual']
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Código Actual")

    def validar_estado(self, row, index):
        if str(row['Estado']) not in ['NaN', 'nan'] and len(str(row['Estado']).strip()) > 0:
            if str(row['Estado']).lower().strip() == 'regular':
                return 'R'
            if str(row['Estado']).lower().strip() == 'malo':
                return 'M'
            if str(row['Estado']).lower().strip() == 'bueno':
                return 'B'
            return self.agregar_log_validacion_values(
                "Dato Incorrecto en la fila: " + str(index) + " y columna: Estado")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Estado")

    def validar_costo(self, row, index):
        if str(row['Costo de Adquisición']) not in ['NaN', 'nan'] and len(str(row['Costo de Adquisición']).strip()) > 0:
            try:
                return float(row['Cantidad'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Costo de Adquisición")

        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Costo de Adquisición")

    def validar_depreciacion(self, row, index):
        if str(row['Depreciación (SI=S; NO=N)']) not in ['NaN', 'nan'] and len(
                str(row['Depreciación (SI=S; NO=N)']).strip()) > 0:
            if row['Depreciación (SI=S; NO=N)'] == 'S':
                return 'S'
            if row['Depreciación (SI=S; NO=N)'] == 'N':
                return 'N'
            return self.agregar_log_validacion_values(
                "Dato Incorrecto en la fila: " + str(index) + " y columna: Tipo de Estado")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Tipo de Estado")

    def validar_empleado(self, row, index):
        if str(row['Nº Cédula /No. Pasaporte']) not in ['NaN', 'nan'] and len(
                str(row['Nº Cédula /No. Pasaporte']).strip()) > 0:
            res = self.env['ges.rrhh.empleado'].search(
                [('numero_identificacion', '=', str(row['Nº Cédula /No. Pasaporte']))])
            if res:
                return res.id
            return self.agregar_log_validacion_values(
                "No existe el empleado en la fila: " + str(index) + " y columna: Nº Cédula /No. Pasaporte")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Nº Cédula /No. Pasaporte")

    def validar_items(self, row, index, tipo):
        if str(row['Ítem Prespuestario/ Renglón']) not in ['NaN', 'nan'] and len(
                str(row['Ítem Prespuestario/ Renglón']).strip()) > 0:
            res = self.env['ges.cat.cue.item'].search([('id', '=', int(row['Ítem Prespuestario/ Renglón']))])
            if res:
                if tipo:
                    return res.id
                return res.item_padre_id.id
            return self.agregar_log_validacion_values(
                "Error en la fila: " + str(index) + " y columna: Ítem Prespuestario/ Renglón")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Ítem Prespuestario/ Renglón")

    def validar_codigo_proyecto(self, row, index):
        if str(row['Código Tipo de Proyecto']) not in ['NaN', 'nan'] and len(
                str(row['Código Tipo de Proyecto']).strip()) > 0:
            return row['Código Tipo de Proyecto']
        return ""

    def validar_cuenta_contable(self, row, index):
        if str(row['Código de la Cuenta Contable']) not in ['NaN', 'nan'] and len(
                str(row['Código de la Cuenta Contable']).strip()) > 0:
            res = self.env['ges.cat.cue.cuenta'].search([('codigo', 'like', str(row['Código de la Cuenta Contable']))])
            if res:
                return res.id
            return self.agregar_log_validacion_values(
                "No existe el Cuenta Contable en la fila: " + str(index) + " y columna: Código de la Cuenta Contable")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Código de la Cuenta Contable")

    def validar_valor_contable(self, row, index):
        if str(row['Valor Contable']) not in ['NaN', 'nan'] and len(str(row['Valor Contable']).strip()) > 0:
            try:
                return float(row['Valor Contable'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Valor Contable")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Valor Contable")

    def validar_valor_residual(self, row, index):
        if str(row['Valor Residual']) not in ['NaN', 'nan'] and len(str(row['Valor Residual']).strip()) > 0:
            try:
                return float(row['Valor Residual'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Valor Residual")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Valor Residual")

    def validar_valor_libros(self, row, index):
        if str(row['Valor en Libros']) not in ['NaN', 'nan'] and len(str(row['Valor en Libros']).strip()) > 0:
            try:
                return float(row['Valor en Libros'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Valor en Libros")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Valor en Libros")

    def validar_valor_dep_acumulada(self, row, index):
        if str(row['Valor Depreciación Acumulada']) not in ['NaN', 'nan'] and len(
                str(row['Valor Depreciación Acumulada']).strip()) > 0:
            try:
                return float(row['Valor Depreciación Acumulada'])
            except:
                return self.agregar_log_validacion_values(
                    "Campo Incorrecto en la fila: " + str(index) + " y columna: Valor Depreciación Acumulada")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Valor Depreciación Acumulada")

    def validar_fecha_depreciacion(self, row, index):
        if str(row['Fecha de la última depreciación']) not in ['NaN', 'nan'] and len(
                str(row['Fecha de la última depreciación']).strip()) > 0:
            try:
                return row['Fecha de la última depreciación'].date()
            except:
                return self.agregar_log_validacion_values(
                    "Fecha Incorrecta en la fila: " + str(index) + " y columna: Fecha de la última depreciación")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Fecha de la última depreciación")

    def validar_observaciones(self, row, index):
        if str(row['OBSERVACIONES']) not in ['NaN', 'nan']:
            return str(row['OBSERVACIONES'])
        return False

    def validar_serie(self, row, index):
        if str(row['Serie']) not in ['NaN', 'nan'] and len(
                str(row['Serie']).strip()) > 0:
            self._buscar_datos_db("serie", index, str(row['Serie']))
            return str(row['Serie'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Serie")

    def validar_modelo(self, row, index):
        if str(row['Modelo']) not in ['NaN', 'nan'] and len(
                str(row['Modelo']).strip()) > 0:
            return str(row['Modelo'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Modelo")

    def validar_marca(self, row, index):
        if str(row['Marca']) not in ['NaN', 'nan'] and len(
                str(row['Marca']).strip()) > 0:
            return str(row['Marca'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Marca")

    def validar_color(self, row, index):
        try:
            if str(row['Color']) not in ['NaN', 'nan'] and len(
                    str(row['Color']).strip()) > 0:
                return str(row['Color'])
            return self.agregar_log_validacion_values(
                "Existe un campo vacío en la fila: " + str(index) + " y columna: Color")
        except:
            if str(row['Color ']) not in ['NaN', 'nan'] and len(
                    str(row['Color ']).strip()) > 0:
                return str(row['Color '])
            return self.agregar_log_validacion_values(
                "Existe un campo vacío en la fila: " + str(index) + " y columna: Color")

    def validar_dimensiones(self, row, index):
        if str(row['Dimensiones']) not in ['NaN', 'nan']:
            return str(row['Dimensiones'])
        return False

    def validar_material_mueble(self, row, index):
        if str(row['Material']) not in ['NaN', 'nan'] and len(str(row['Material']).strip()) > 0:
            self.env.cr.execute("""select m.id as id  from act_mue_material m where lower(m.material) = lower(%s)""",
                                (str(row['Material']),))
            res = self.env.cr.dictfetchall()
            if len(res):
                return res[0]['id']
            return self.env['act.mue.material'].create({
                'codigo': default_codigo_name(self, 'act.mue.material', 4),
                'material': str(row['Material'])}).id
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Material")

    def validar_clase_veh(self, row, index):
        if str(row['Clase']) not in ['NaN', 'nan'] and len(str(row['Clase']).strip()) > 0:
            self.env.cr.execute("""select c.id as id  from act_veh_vehiculosclase c where lower(c.tipo) = lower(%s)""",
                                (str(row['Clase']),))
            res = self.env.cr.dictfetchall()
            if len(res):
                return res[0]['id']
            return self.env['act.veh.vehiculosclase'].create({
                'codigo': default_codigo_name(self, 'act.veh.vehiculosclase', 4),
                'tipo': str(row['Clase'])}).id
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Clase")

    def validar_tipo_veh(self, row, index):
        if str(row['Tipo']) not in ['NaN', 'nan'] and len(str(row['Tipo']).strip()) > 0:
            self.env.cr.execute("""select c.id as id  from act_veh_vehiculostipo c where lower(c.tipo) = lower(%s)""",
                                (str(row['Tipo']),))
            res = self.env.cr.dictfetchall()
            if len(res):
                return res[0]['id']
            return self.env['act.veh.vehiculostipo'].create({
                'codigo': default_codigo_name(self, 'act.veh.vehiculostipo', 4),
                'tipo': str(row['Tipo'])}).id
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Tipo")

    def validar_motor(self, row, index):
        if str(row['Nº Motor']) not in ['NaN', 'nan'] and len(
                str(row['Nº Motor']).strip()) > 0:
            self._buscar_datos_db("n_motor", index, str(row['Nº Motor']))
            return str(row['Nº Motor'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Nº Motor")

    def validar_clasis(self, row, index):
        if str(row['Nº Chasis']) not in ['NaN', 'nan'] and len(
                str(row['Nº Chasis']).strip()) > 0:
            self._buscar_datos_db("n_chasis", index, str(row['Nº Chasis']))
            return str(row['Nº Chasis'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Nº Chasis")

    def validar_anio_fabricacion(self, row, index):
        if str(row['Año de Fabricación']) not in ['NaN', 'nan'] and len(
                str(row['Año de Fabricación']).strip()) > 0:
            return str(row['Año de Fabricación'])
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Año de Fabricación")

    def validar_placa(self, row, index):
        if str(row['Placa']) not in ['NaN', 'nan'] and len(
                str(row['Placa']).strip()) > 0:
            placa = str(row['Placa']).strip().replace('-', '').replace(' ', '')
            if 5 < len(placa) < 8:
                if re.match("^[A-Z | a-z]{3}$", placa[0:3]) is None:
                    return self.agregar_log_validacion_values(
                        "Placa Incorrecta un campo vacío en la fila: " + str(index) + " y columna: Placa")
                if len(placa) == 6:
                    if re.match("^[0-9]{3}$", placa[3:6]) is None:
                        return self.agregar_log_validacion_values(
                            "Placa Incorrecta en la fila: " + str(index) + " y columna: Placa")
                elif len(placa) == 7:
                    if re.match("^[0-9]{4}$", placa[3:7]) is None:
                        return self.agregar_log_validacion_values(
                            "Placa Incorrecta en la fila: " + str(index) + " y columna: Placa")
                placa = placa[:3] + "-" + placa[3:]
                self._buscar_datos_db("placa", index, placa.upper())
                return placa.upper()
            else:
                return self.agregar_log_validacion_values(
                    "Placa Incorrecta en la fila: " + str(index) + " y columna: Placa")
        return self.agregar_log_validacion_values(
            "Existe un campo vacío en la fila: " + str(index) + " y columna: Placa")

    def validar_color_veh(self, row, index, bandera=True):
        if bandera:
            if str(row['Color Primario']) not in ['NaN', 'nan'] and len(
                    str(row['Color Primario']).strip()) > 0:
                return str(row['Color Primario'])
            return self.agregar_log_validacion_values(
                "Existe un campo vacío en la fila: " + str(
                    index) + " y columna: Año de FabricaciónAño de Color Primario")
        if str(row['Color Secundario']) not in ['NaN', 'nan'] and len(
                str(row['Color Secundario']).strip()) > 0:
            return str(row['Color Secundario'])
        return ""

    def validar_bien(self, cabecera, row, inndex, tipo):
        if tipo == '1':
            cabecera.update({'bienes_muebles_id':
                                 [[0, 0,
                                   {'dato_icorrecto': False,
                                    'serie': self.validar_serie(row, inndex),
                                    'marca': self.validar_marca(row, inndex),
                                    'modelo': self.validar_modelo(row, inndex),
                                    'color': self.validar_color(row, inndex),
                                    'material_id': self.validar_material_mueble(row, inndex),
                                    'dimensiones': self.validar_dimensiones(row, inndex),
                                    'cabecera': False}]]})
        if tipo == '2':
            cabecera.update({'vehiculos_id':
                                 [[0, 0,
                                   {'dato_icorrecto': False,
                                    'serie': self.validar_serie(row, inndex),
                                    'modelo': self.validar_modelo(row, inndex),
                                    'marca': self.validar_marca(row, inndex),
                                    'tipo_vehiculo_id': self.validar_tipo_veh(row, inndex),
                                    'clase_vehiculo_id': self.validar_clase_veh(row, inndex),
                                    'n_motor': self.validar_motor(row, inndex),
                                    'n_chasis': self.validar_clasis(row, inndex),
                                    'anio_fabricacion': self.validar_anio_fabricacion(row, inndex),
                                    'placa': self.validar_placa(row, inndex),
                                    'color_primerio': self.validar_color_veh(row, inndex, True),
                                    'color_secundario': self.validar_color_veh(row, inndex, False),
                                    'cabecera': False}]]})
        return cabecera

    def generar_cabecera(self, row, index, tipo):
        cabecera = {'codigo': default_codigo_name(self, 'act.cabacera', 5),
                    'bodega_id': self.bodega_id.id,
                    'tipo_activo': self.validar_tipo_activo(row, index),
                    'fecha_ingreso': self.validar_fecha_ingreso(row, index),
                    'codigo_bien_padre': self.validar_codigo_bien_padre(row, index),
                    'producto_id': self.valida_producto(row, index),
                    'descripcion': self.validar_descripcion(row, index),
                    'cantidad': self.validar_cantidad(row, index),
                    'org_ingreso': 'M',
                    'tipo_respaldo_id': 1,
                    'clase_respaldo_id': 1,
                    'tip_comprobante': self.validar_comprobante(row, index),
                    'fecha_comprobante': self.validar_fecha_comprobante(row, index),
                    'codigo_actual': self.validar_codigo_actual(row, index),
                    'estado': self.validar_estado(row, index),
                    'producto_costo': self.validar_costo(row, index),
                    'depreciacion': self.validar_depreciacion(row, index),
                    'empleado_id': self.validar_empleado(row, index),
                    'item_padre': self.validar_items(row, index, False),
                    'item_hijo': self.validar_items(row, index, True),
                    'codigo_proyecto': self.validar_codigo_proyecto(row, index),
                    'cuenta_contable': self.validar_cuenta_contable(row, index),
                    'valor_contable': self.validar_valor_contable(row, index),
                    'valor_residual': self.validar_valor_residual(row, index),
                    'valor_libros': self.validar_valor_libros(row, index),
                    'valor_dep_acumulada': self.validar_valor_dep_acumulada(row, index),
                    'fecha_u_depreciacion': self.validar_fecha_depreciacion(row, index),

                    'certificado_id': False,

                    'vida_util_id': False,
                    'vida_util_num': 0,
                    'cambiar_num_vida': False,
                    'vida_anios': False,

                    'compra_id': False,
                    'cantidad_compra': 1,
                    'cantidad_ingresar': 1,
                    'observaciones': self.validar_observaciones(row, index),
                    'tipo_herencia': tipo,
                    'valor_mostrar': 6,
                    'duplicacion_datos_catidad': True,
                    'duplicacion_datos': False,
                    'repetir_datos': False,
                    'tipo_herencia_item': False, }
        return self.validar_bien(cabecera, row, index, tipo)

    def validar_head(self, lista, tipo):
        self.error_head(list(filter(lambda x: x == 'Activo Fijo (BLD) o Control Administrativo (BCA)', lista)),
                        'Activo Fijo (BLD) o Control Administrativo (BCA)')
        self.error_head(list(filter(lambda x: x == 'Fecha de ingreso del Bien de Larga Duración', lista)),
                        'Fecha de ingreso del Bien de Larga Duración')
        self.error_head(list(filter(lambda x: x == 'Forma de Ingreso del Bien', lista)),
                        'Forma de Ingreso del Bien')
        self.error_head(list(filter(lambda x: x == 'Identificador', lista)), 'Identificador')
        self.error_head(list(filter(lambda x: x == 'Descripción / Características del Bien', lista)),
                        'Descripción / Características del Bien')
        self.error_head(list(filter(lambda x: x == 'Cantidad', lista)), 'Cantidad')
        self.error_head(list(filter(lambda x: x == 'Tipo de Comprobante', lista)), 'Tipo de Comprobante')
        self.error_head(list(filter(lambda x: x == 'Fecha del Comprobante', lista)), 'Fecha del Comprobante')
        self.error_head(list(filter(lambda x: x == 'Código Actual', lista)), 'Código Actual')
        self.error_head(list(filter(lambda x: x == 'Estado', lista)), 'Estado')
        self.error_head(list(filter(lambda x: x == 'Costo de Adquisición', lista)), 'Costo de Adquisición')
        self.error_head(list(filter(lambda x: x == 'Depreciación (SI=S; NO=N)', lista)),
                        'Depreciación (SI=S; NO=N)')
        self.error_head(list(filter(lambda x: x == 'Nº Cédula /No. Pasaporte', lista)), 'Nº Cédula /No. Pasaporte')
        self.error_head(list(filter(lambda x: x == 'Partidas Presupuestarias', lista)), 'Partidas Presupuestarias')
        self.error_head(list(filter(lambda x: x == 'Ítem Prespuestario/ Renglón', lista)),
                        'Ítem Prespuestario/ Renglón')
        self.error_head(list(filter(lambda x: x == 'Código Tipo de Proyecto', lista)), 'Código Tipo de Proyecto')
        self.error_head(list(filter(lambda x: x == 'Código de la Cuenta Contable', lista)),
                        'Código de la Cuenta Contable')
        self.error_head(list(filter(lambda x: x == 'Valor Residual', lista)), 'Valor Residual')
        self.error_head(list(filter(lambda x: x == 'Valor en Libros', lista)), 'Valor en Libros')
        self.error_head(list(filter(lambda x: x == 'Valor Depreciación Acumulada', lista)),
                        'Valor Depreciación Acumulada')
        self.error_head(list(filter(lambda x: x == 'Fecha de la última depreciación', lista)),
                        'Fecha de la última depreciación')
        self.error_head(list(filter(lambda x: x == 'Vida Útil', lista)), 'Vida Útil')
        self.error_head(list(filter(lambda x: x == 'OBSERVACIONES', lista)), 'OBSERVACIONES')

        if tipo in ['1', '2']:
            self.error_head(list(filter(lambda x: x == 'Serie', lista)), 'Serie')
            self.error_head(list(filter(lambda x: x == 'Modelo', lista)), 'Modelo')
            self.error_head(list(filter(lambda x: x == 'Marca', lista)), 'Marca')
        if tipo in ['3', '4', '5']:
            self.error_head(list(filter(lambda x: x == 'Identificación', lista)), 'Identificación')
            self.error_head(list(filter(lambda x: x == 'Características únicas', lista)), 'Características únicas')
            self.error_head(list(filter(lambda x: x == 'Raza/ Otros', lista)), 'Raza/ Otros')
        if tipo in ['6', '7', '8', '9']:
            self.error_head(list(filter(lambda x: x == 'Identificación', lista)), 'Identificación')
            self.error_head(list(filter(lambda x: x == 'Características únicas', lista)), 'Características únicas')
            self.error_head(list(filter(lambda x: x == 'Marca', lista)), 'Marca')

        if tipo == '1':
            self.error_head(list(filter(lambda x: x.strip() == 'Color', lista)), 'Color')
            self.error_head(list(filter(lambda x: x == 'Material', lista)), 'Material')
            self.error_head(list(filter(lambda x: x == 'Dimensiones', lista)), 'Dimensiones')
        if tipo == '2':
            self.error_head(list(filter(lambda x: x == 'Clase', lista)), 'Clase')
            self.error_head(list(filter(lambda x: x == 'Tipo', lista)), 'Tipo')
            self.error_head(list(filter(lambda x: x == 'Nº Motor', lista)), 'Nº Motor')
            self.error_head(list(filter(lambda x: x == 'Nº Chasis', lista)), 'Nº Chasis')
            self.error_head(list(filter(lambda x: x == 'Año de Fabricación', lista)), 'Año de Fabricación')
            self.error_head(list(filter(lambda x: x == 'Placa', lista)), 'Placa')
            self.error_head(list(filter(lambda x: x == 'Color Primario', lista)), 'Color Primario')
            self.error_head(list(filter(lambda x: x == 'Color Secundario', lista)), 'Color Secundario')
        if tipo == '3':
            self.error_head(list(filter(lambda x: x == 'Material de construcción', lista)),
                            'Material de construcción')
            self.error_head(list(filter(lambda x: x == 'Propietario registrado en el Municipio', lista)),
                            'Propietario registrado en el Municipio')
            self.error_head(list(filter(lambda x: x == 'Clave Catastral', lista)), 'Clave Catastral')
            self.error_head(list(filter(lambda x: x == 'Nº de Predio', lista)), 'Nº de Predio')
            self.error_head(list(filter(lambda x: x == 'Valor avalúo Municipal', lista)), 'Valor avalúo Municipal')
            self.error_head(list(filter(lambda x: x == 'Año avalúo Municipal', lista)), 'Año avalúo Municipal')
            self.error_head(list(filter(lambda x: x == 'Área del Predio m2', lista)), 'Área del Predio m2')
            self.error_head(list(filter(lambda x: x == 'Área de Construcción m2', lista)),
                            'Área de Construcción m2')
            self.error_head(list(filter(lambda x: x == 'Nº de Pisos', lista)), 'Nº de Pisos')
            self.error_head(list(filter(lambda x: x == 'Provincia', lista)), 'Provincia')
            self.error_head(list(filter(lambda x: x == 'Cantón', lista)), 'Cantón')
            self.error_head(list(filter(lambda x: x == 'Ciudad', lista)), 'Ciudad')
            self.error_head(list(filter(lambda x: x == 'Parroquia', lista)), 'Parroquia')
            self.error_head(list(filter(lambda x: x == 'Zona', lista)), 'Zona')
            self.error_head(list(filter(lambda x: x == 'Sector', lista)), 'Sector')
            self.error_head(list(filter(lambda x: x == 'Calle Principal', lista)), 'Calle Principal')
            self.error_head(list(filter(lambda x: x == 'Nomenclatura', lista)), 'Nomenclatura')
            self.error_head(list(filter(lambda x: x == 'Calle Secundaria', lista)), 'Calle Secundaria')
            self.error_head(list(filter(lambda x: x == 'Nº de Escritura', lista)), 'Nº de Escritura')
            self.error_head(list(filter(lambda x: x == 'Fecha de la Escritura', lista)), 'Fecha de la Escritura')
            self.error_head(list(filter(lambda x: x == 'Notaría', lista)), 'Notaría')
            self.error_head(list(filter(lambda x: x == 'Beneficiario del contrato', lista)),
                            'Beneficiario del contrato')
            self.error_head(list(filter(lambda x: x == 'Fecha del contrato', lista)), 'Fecha del contrato')
            self.error_head(list(filter(lambda x: x == 'Tiempo de duración', lista)), 'Tiempo de duración')
            self.error_head(list(filter(lambda x: x == 'Monto / Canon Actual', lista)), 'Monto / Canon Actual')
        if tipo == '4':
            self.error_head(list(filter(lambda x: x == 'Sexo  (M=Macho; H = Hembra)', lista)),
                            'Sexo  (M=Macho; H = Hembra)')
            self.error_head(list(filter(lambda x: x == 'Fecha de Nacimiento o compra', lista)),
                            'Fecha de Nacimiento o compra')
            self.error_head(list(filter(lambda x: x == 'Edad', lista)), 'Edad')
            self.error_head(list(filter(lambda x: x == 'Peso', lista)), 'Peso')
            self.error_head(list(filter(lambda x: x == 'No. Arete', lista)), 'No. Arete')
        if tipo == '5':
            self.error_head(list(filter(lambda x: x == 'Tipo de Cultivo', lista)), 'Finalidad del cultivo')
            self.error_head(list(filter(lambda x: x == 'Finalidad del cultivo', lista)), 'Finalidad del cultivo')
            self.error_head(list(filter(lambda x: x == 'Fecha de Siembra', lista)), 'Fecha de Siembra')
            self.error_head(list(filter(lambda x: x == 'Área de Siembra m2', lista)), 'Área de Siembra m2')
        if tipo == '6':
            self.error_head(list(filter(lambda x: x == 'Nombre de la Obra', lista)), 'Nombre de la Obra')
            self.error_head(list(filter(lambda x: x == 'Época', lista)), 'Época')
            self.error_head(list(filter(lambda x: x == 'Pintura', lista)), 'Pintura')
            self.error_head(list(filter(lambda x: x == 'Autor', lista)), 'Autor')
            self.error_head(list(filter(lambda x: x == 'Estilo', lista)), 'Estilo')
            self.error_head(list(filter(lambda x: x == 'Dimensiones', lista)), 'Dimensiones')
            self.error_head(list(filter(lambda x: x == 'Artes Menores', lista)), 'Artes Menores')
            self.error_head(list(filter(lambda x: x == 'Técnicas Decorativas', lista)), 'Técnicas Decorativas')
            self.error_head(list(filter(lambda x: x == 'Procedencia', lista)), 'Procedencia')
            self.error_head(list(filter(lambda x: x == 'Estado de Conservación', lista)), 'Estado de Conservación')
            self.error_head(list(filter(lambda x: x == 'Estado de Integridad', lista)), 'Estado de Integridad')
        if tipo == '7':
            self.error_head(list(filter(lambda x: x == 'Nº. Pieza (Código Actual)', lista)),
                            'Nº. Pieza (Código Actual)')
            self.error_head(list(filter(lambda x: x == 'Registro Patrimonial', lista)), 'Registro Patrimonial')
            self.error_head(list(filter(lambda x: x == 'Especificación y Título', lista)),
                            'Especificación y Título')
            self.error_head(list(filter(lambda x: x == 'Época', lista)), 'Época')
            self.error_head(list(filter(lambda x: x == 'Autor', lista)), 'Autor')
            self.error_head(list(filter(lambda x: x == 'Material de la escultura', lista)),
                            'Material de la escultura')
            self.error_head(list(filter(lambda x: x == 'Técnica Decorativa', lista)), 'Técnica Decorativa')
            self.error_head(list(filter(lambda x: x == 'Dimensiones', lista)), 'Dimensiones')
            self.error_head(list(filter(lambda x: x == 'Inscripciones', lista)), 'Inscripciones')
            self.error_head(list(filter(lambda x: x == 'Fecha de realización', lista)), 'Fecha de realización')
            self.error_head(list(filter(lambda x: x == 'Fecha de requisición o procedencia', lista)),
                            'Fecha de requisición o procedencia')
        if tipo == '8':
            self.error_head(list(filter(lambda x: x == 'Nombre de la Obra', lista)), 'Nombre de la Obra')
            self.error_head(list(filter(lambda x: x == 'Ubicación Física ', lista)), 'Ubicación Física ')
            self.error_head(list(filter(lambda x: x == 'Procedencia', lista)), 'Procedencia')
            self.error_head(list(filter(lambda x: x == 'Material', lista)), 'Material')
            self.error_head(list(filter(lambda x: x == 'Cultura', lista)), 'Cultura')
            self.error_head(list(filter(lambda x: x == 'Dimensiones', lista)), 'Dimensiones')
            self.error_head(list(filter(lambda x: x == 'Morfología', lista)), 'Morfología')
            self.error_head(list(filter(lambda x: x == 'Técnicas de Elaboración', lista)),
                            'Técnicas de Elaboración')
            self.error_head(list(filter(lambda x: x == 'Decoración', lista)), 'Decoración')
            self.error_head(list(filter(lambda x: x == '% de integridad', lista)), '% de integridad')
            self.error_head(list(filter(lambda x: x == '% de conservación', lista)), '% de conservación')
        if tipo == '9':
            self.error_head(list(filter(lambda x: x == 'Título de la Obra', lista)), 'Título de la Obra')
            self.error_head(list(filter(lambda x: x == 'Autor', lista)), 'Autor')
            self.error_head(list(filter(lambda x: x == 'Editorial', lista)), 'Editorial')
            self.error_head(list(filter(lambda x: x == 'Fecha Edición', lista)), 'Fecha Edición')
            self.error_head(list(filter(lambda x: x == 'Nº Edición', lista)), 'Nº Edición')
            self.error_head(list(filter(lambda x: x == 'Clasificación Bibliográfica', lista)),
                            'Clasificación Bibliográfica')

    def error_head(self, elem, tipo):
        if not elem:
            self.agregar_log_validacion("Se necesita que el documento de excel tenga una cabecera llamada: " + tipo,
                                        "D")
            self.head = True

    def _buscar_datos_db(self, atributo, index, value):
        global bandera
        if atributo == 'serie':
            bandera = False
            bandera = self.env['act.esc.escultura'].search([('serie', '=', value)]) or \
                      self.env['act.veh.vehiculos'].search([('serie', '=', value)]) or \
                      self.env['act.pin.pinacoteca'].search([('serie', '=', value)]) or \
                      self.env['act.mue.bienesmuebles'].search([('serie', '=', value)]) or \
                      self.env['act.arq.arqueologia'].search([('serie', '=', value)]) or \
                      self.env['act.lib.libroscolecciones'].search([('serie', '=', value)])

        if atributo == 'identificacion':
            bandera = self.env['act.inm.inmueble'].search([('identificacion', '=', value)]) or \
                      self.env['act.ani.animalvivo'].search([('identificacion', '=', value)]) or \
                      self.env['act.bos.bosquesplantas'].search([('identificacion', '=', value)])

        if atributo == 'caratesiticas_unicas':
            bandera = self.env['act.arq.arqueologia'].search(
                [('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.ani.animalvivo'].search(
                          [('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.bos.bosquesplantas'].search(
                          [('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.inm.inmueble'].search([('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.esc.escultura'].search(
                          [('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.lib.libroscolecciones'].search(
                          [('caratesiticas_unicas', '=', value)]) or \
                      self.env['act.pin.pinacoteca'].search([('caratesiticas_unicas', '=', value)])
        # inmbueble
        if atributo == 'num_arete':
            bandera = self.env['act.ani.animalvivo'].search([('num_arete', '=', value)])
        # inmbueble
        if atributo == 'clave_catastral':
            bandera = self.env['act.inm.inmueble'].search([('clave_catastral', '=', value)])
        if atributo == 'num_predio':
            bandera = self.env['act.inm.inmueble'].search([('num_predio', '=', value)])
        if atributo == 'num_escritura':
            bandera = self.env['act.inm.inmueble'].search([('num_escritura', '=', value)])

        # vehiculo
        if atributo == 'n_motor':
            bandera = self.env['act.veh.vehiculos'].search([('n_motor', '=', value)])
        if atributo == 'n_chasis':
            bandera = self.env['act.veh.vehiculos'].search([('n_chasis', '=', value)])
        if atributo == 'placa':
            bandera = self.env['act.veh.vehiculos'].search([('placa', '=', value)])

        if bandera:
            return self.agregar_log_validacion_values(
                "Ya existe un Bien Registrado con esta " + atributo + " (" + value + ")  \n Ubicado en la Fila " + str(
                    index) + " y columna Identificacion")
