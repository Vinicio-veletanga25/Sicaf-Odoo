from ..models import act_ani
from ..models import act_arq
from ..models import act_bos
from ..models import act_esc
from ..models import act_inm
from ..models import act_lib
from ..models import act_mue
from ..models import act_pin
from ..models import act_veh
from odoo import api
from odoo.exceptions import ValidationError


def _busca_datos_regitradoas(self, tipo, atributo):
    msj1, msj2 = _definir_mensaje(atributo)
    if self[atributo] != 'N/A' and self[atributo] != 'NA':
        if _buscar_datos_db(self, atributo):
            return True, msj1
        list_1 = self.cabecera[tipo].filtered(lambda b: b[atributo] == self[atributo] and b.id.ref)
        if len(list_1) == 0:
            return False, ""
        if len(list_1) == 1:
            list_2 = self.cabecera[tipo][:-1].filtered(lambda b: b[atributo] == self[atributo])
            if len(list_1) == len(list_2):
                return False, ""
        list_2 = self.cabecera[tipo].filtered(lambda b: b[atributo] == self[atributo])
        if len(list(set(list_1)|set(list_2))) >= 2:
            return True, msj2

    return False, ""


def _buscar_datos_db(self, atributo):
    if atributo == 'serie':
        return self.env['act.esc.escultura'].search([('serie', '=', self.serie)]) or \
               self.env['act.veh.vehiculos'].search([('serie', '=', self.serie)]) or \
               self.env['act.pin.pinacoteca'].search([('serie', '=', self.serie)]) or \
               self.env['act.mue.bienesmuebles'].search([('serie', '=', self.serie)]) or \
               self.env['act.arq.arqueologia'].search([('serie', '=', self.serie)]) or \
               self.env['act.lib.libroscolecciones'].search([('serie', '=', self.serie)])

    if atributo == 'identificacion':
        return self.env['act.inm.inmueble'].search([('identificacion', '=', self.identificacion)]) or \
               self.env['act.ani.animalvivo'].search([('identificacion', '=', self.identificacion)]) or \
               self.env['act.bos.bosquesplantas'].search([('identificacion', '=', self.identificacion)])

    if atributo == 'caratesiticas_unicas':
        return self.env['act.arq.arqueologia'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.ani.animalvivo'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.bos.bosquesplantas'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.inm.inmueble'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.esc.escultura'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.lib.libroscolecciones'].search(
                   [('caratesiticas_unicas', '=', self.caratesiticas_unicas)]) or \
               self.env['act.pin.pinacoteca'].search([('caratesiticas_unicas', '=', self.caratesiticas_unicas)])
    # inmbueble
    if atributo == 'num_arete':
        return self.env['act.ani.animalvivo'].search([('num_arete', '=', self.num_arete)])

    # inmbueble
    if atributo == 'clave_catastral':
        return self.env['act.inm.inmueble'].search([('clave_catastral', '=', self.clave_catastral)])
    if atributo == 'num_predio':
        return self.env['act.inm.inmueble'].search([('num_predio', '=', self.num_predio)])
    if atributo == 'num_escritura':
        return self.env['act.inm.inmueble'].search([('num_escritura', '=', self.num_escritura)])

    # vehiculo
    if atributo == 'n_motor':
        return self.env['act.veh.vehiculos'].search([('n_motor', '=', self.n_motor)])
    if atributo == 'n_chasis':
        return self.env['act.veh.vehiculos'].search([('n_chasis', '=', self.n_chasis)])
    if atributo == 'placa':
        return self.env['act.veh.vehiculos'].search([('placa', '=', self.placa)])


def _definir_mensaje(atributo):
    if atributo == 'serie':
        return 'Ya existe un Bien REGISTRADO con esta SERIE', \
               'Ya existe un Bien por INGRESAR con esta SERIE'
    if atributo == 'identificacion':
        return 'Ya existe un Bien REGISTRADO con esta IDENTIFICACIÓM', \
               'Ya existe un Bien por INGRESAR con esta IDENTIFICACIÓM'
    if atributo == 'caratesiticas_unicas':
        return 'Ya existe un Bien REGISTRADO con esta Características únicas', \
               'Ya existe un Bien por INGRESAR con esta Características únicas'

    # Inmuebles
    if atributo == 'clave_catastral':
        return 'Ya existe un Inmueble REGISTRADO con esta Clave Catastral', \
               'Ya existe un Inmueble por INGRESAR con esta Clave Catastral'
    if atributo == 'num_predio':
        return 'Ya existe un Inmueble REGISTRADO con este Nº de Predio', \
               'Ya existe un Inmueble por INGRESAR con este Nº de Predio'
    if atributo == 'num_escritura':
        return 'Ya existe un Inmueble REGISTRADO con este Nº de Escritura', \
               'Ya existe un Inmueble por INGRESAR con este Nº de Escritura'

    # Vehiculo
    if atributo == 'n_motor':
        return 'Ya existe un Vehículo REGISTRADO con este MOTOR', \
               'Ya existe un Vehículo por INGRESAR con este MOTOR'
    if atributo == 'n_chasis':
        return 'Ya existe un Vehículo REGISTRADO con este CHASIS', \
               'Ya existe un Vehículo por INGRESAR con este CHASIS'
    if atributo == 'placa':
        return 'Ya existe un Vehículo REGISTRADO con este PLACA', \
               'Ya existe un Vehículo por INGRESAR con este PLACA'
    # animal
    if atributo == 'num_arete':
        return 'Ya existe un Animal REGISTRADO con este No. Arete', \
               'Ya existe un Animal por INGRESAR con este No. Arete'

    return "a ", 'B'


class AnimalVivo(act_ani.AnimalVivo):
    @api.onchange('identificacion')
    def _change_identificacion(self):
        if self.identificacion:
            bandera, msj = _busca_datos_regitradoas(self, 'animal_vivo_id', 'identificacion')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'animal_vivo_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('num_arete')
    def _change_num_arete(self):
        if self.num_arete:
            bandera, msj = _busca_datos_regitradoas(self, 'animal_vivo_id', 'num_arete')
            if bandera:
                raise ValidationError(msj)


class Arqueologia(act_arq.Arqueologia):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'arqueologia_id', 'serie')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'arqueologia_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)


class BosquesPlantas(act_bos.BosquesPlantas):
    @api.onchange('identificacion')
    def _change_identificacion(self):
        if self.identificacion:
            bandera, msj = _busca_datos_regitradoas(self, 'bosques_plantas_id', 'identificacion')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'bosques_plantas_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)


class Escultura(act_esc.Escultura):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'escultura_id', 'serie')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'escultura_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)


class Inmueble(act_inm.Inmueble):
    @api.onchange('identificacion')
    def _change_identificacion(self):
        if self.identificacion:
            bandera, msj = _busca_datos_regitradoas(self, 'inmueble_id', 'identificacion')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'inmueble_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('num_predio')
    def _change_num_predio(self):
        if self.num_predio:
            bandera, msj = _busca_datos_regitradoas(self, 'inmueble_id', 'num_predio')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('num_escritura')
    def _change_num_escritura(self):
        if self.num_escritura:
            bandera, msj = _busca_datos_regitradoas(self, 'inmueble_id', 'num_escritura')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('clave_catastral')
    def _change_clave_catastral(self):
        if self.clave_catastral:
            bandera, msj = _busca_datos_regitradoas(self, 'inmueble_id', 'clave_catastral')
            if bandera:
                raise ValidationError(msj)


class LibrosColecciones(act_lib.LibrosColecciones):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'libros_colecciones_id', 'serie')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'libros_colecciones_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)


class BienesMuebles(act_mue.BienesMuebles):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'bienes_muebles_id', 'serie')
            if bandera:
                raise ValidationError(msj)


class Pinacoteca(act_pin.Pinacoteca):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'pinacoteca_id', 'serie')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('caratesiticas_unicas')
    def _change_caratesiticas_unicas(self):
        if self.caratesiticas_unicas:
            bandera, msj = _busca_datos_regitradoas(self, 'pinacoteca_id', 'caratesiticas_unicas')
            if bandera:
                raise ValidationError(msj)


class Vehiculos(act_veh.Vehiculos):
    @api.onchange('serie')
    def _change_serie(self):
        if self.serie:
            bandera, msj = _busca_datos_regitradoas(self, 'vehiculos_id', 'serie')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('n_motor')
    def _change_motor(self):
        if self.n_motor:
            bandera, msj = _busca_datos_regitradoas(self, 'vehiculos_id', 'n_motor')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('n_chasis')
    def _change_chasis(self):
        if self.n_chasis:
            bandera, msj = _busca_datos_regitradoas(self, 'vehiculos_id', 'n_chasis')
            if bandera:
                raise ValidationError(msj)

    @api.onchange('placa')
    def _change_placa(self):
        if self.placa:
            bandera, msj = _busca_datos_regitradoas(self, 'vehiculos_id', 'placa')
            if bandera:
                raise ValidationError(msj)
