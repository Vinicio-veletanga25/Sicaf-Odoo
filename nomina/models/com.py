# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
from builtins import print
from functools import _lru_cache_wrapper

from DateTime import DateTime
from odoo import api, fields, models
from odoo.exceptions import ValidationError, UserError
from time import time
import json
import arrow
from datetime import datetime
import datetime as dt
global codigop
codigop = ""
def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)




class Servidores(models.Model):
    _name="servidores"
    _description=" Se crea los servidores"
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo servidor', readonly=False)
     #servidores = fields.Char('Servidor', required=False, size=4, default=lambda self: compute_default_codigo(self, 4),                         help='servidor', readonly=False)
    servidores = fields.Many2one('ges.rrhh.personal',domain="[('codigo_empleado.nombres', '!=','False')]",required=True,ondelete='cascade', string='Servidores')

    aniosr = fields.One2many('anios','servidor_id', string='Años', required=False)
    _sql_constraints = [
        ('personas_unico', 'unique(servidores)', 'SOlo puede haber un servidor igual')
    ]
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.servidores))
        return result

    def crear_servidores(self, user):
        pla = self.env['ges.rrhh.personal'].search(
            [('codigo_empleado.nombres', '!=', 'False')])
        for i in pla:
            self.env['servidores'].create({
                'servidores':i.id
            })
            self.env.cr.commit()
        return pla

    def crear_anios(self,user):
        cli = self.env['ges.rrhh.personal'].search([('codigo_distributivo', '=', int(self.servidores))]).codigo_distributivo
        # print(cli)
        codigoser = self.env['servidores'].search([('servidores', '=', int(cli))]).id
        # print(codigoser)
        idanio = self.env['anios'].search([('servidor_id', '=', int(codigoser))])
        # print(idanio)
        for i in idanio:
            self.env['servidores'].create({'aniosr': i.id})
            # self.env.cr.commit()
        return idanio

    def crear_anios1(self):
        cli = self.env['ges.rrhh.personal'].search([('codigo_distributivo', '=', int(self.servidores))]).codigo_distributivo
        # print(cli)
        codigoser = self.env['servidores'].search([('servidores', '=', int(cli))]).id
        # print(codigoser)
        idanio = self.env['anios'].search([('servidor_id', '=', int(codigoser))])
        # print(idanio)
        for i in idanio:
            self.env['servidores'].create({'aniosr': i.id})
            # self.env.cr.commit()
        return idanio

    @api.onchange('aniosr')
    def hfijadoentrada(self):
        print(self.servidores)
        #self.servidores = self.env['ges.rrhh.personal'].search([('codigo_empleado.nombres', '=', self.servidores)]).codigo
        print("SE PRESENTA LOS SERVIDORES",int(self.servidores))
        self.servidores=self.servidores
        #<field    name="user_id"    ref="base.user_root"    />
        #<field    name="user_id"    ref="base.group_user"    />
        #  SE BUSCA EL HORARIO DEL SERVIDOR
        # tiempoh = self.env['control.horario'].search([('personas', '=', int(self.servidores))]).horarios
        # VARIABLE   DE TIEMPO MAXIMO DE ENTRADA
        # maxima = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempomae1)
        # codigop = self.servidores

class Anios(models.Model):
    _name="anios"

    _description=" Se crea anios"
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo años', readonly=False)
    anios = fields.Date('Años', invisible=True,required=False, size=4, help='Anios', readonly=False)
    anioss = fields.Char('Anios',invisible=False,required=False, size=4, help='Anios', readonly=False)
    servidor_id = fields.Many2one('servidores',string="Codigo Servidor")
    meses = fields.One2many('meses','anios_id', string='MESES', required=False)
    # _sql_constraints = [
    #     ('anios_unico', 'unique(anioss)', 'SOlo puede haber un servidor igual')
    # ]
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.anioss))
        return result

    def crear_anios(self):
        cli = self.env['ges.rrhh.personal'].search([('codigo_distributivo', '=', int(self.servidores))]).codigo_distributivo
        # print(cli)
        codigoser = self.env['servidores'].search([('servidores', '=', int(cli))]).id
        # print(codigoser)
        idanio = self.env['anios'].search([('servidor_id', '=', int(codigoser))])
        # print(idanio)
        for i in idanio:
            self.env['servidores'].create({'aniosr': i.id})
            # self.env.cr.commit()
        return idanio

    @api.onchange('anios')
    def hfijadoentrada(self):
        try:
            print("Este es el anios  >> "+str(datetime.strptime(str(self.anios),'%Y-%m-%d').year))
            self.anios = str(datetime.strptime(str(datetime.strptime(str(self.anios),'%Y-%m-%d').year),'%Y'))
            print(self.anios)
            self.anioss = str(datetime.strptime(str(self.anios),'%Y-%m-%d').year)
            print(self.anioss)
        except ValueError:
            print("Oops!  That was no valid number.  Try again...")

class Meses(models.Model):
    _name="meses"
    _description=" Se crea los Meses"
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo meses', readonly=False)
    meses = fields.Date('Mes', invisible=True, size=4, help='Mes', readonly=False)
    mesess = fields.Char('Meses', invisible=False, required=False, size=4, help='Anios', readonly=False)
    anios_id = fields.Many2one('anios', string="Codigo Anios")
    dias = fields.One2many('dias','meses_id', string='DIAS', required=False)
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.mesess))
        return result

    @api.onchange('meses')
    def hfijadoentrada(self):
        try:
            print("Este es el anios  >> " + str(datetime.strptime(str(self.meses), '%Y-%m-%d').month))
            self.meses = datetime.strptime(str(datetime.strptime(str(self.meses), '%Y-%m-%d').month), '%m')
            print(self.meses)
            self.mesess = str(datetime.strptime(str(self.meses), '%Y-%m-%d').month)
        except ValueError:
            print("Oops!  That was no valid number.  Try again...")
class Dias(models.Model):
    _name="dias"
    _description=" Se crea los Dias"
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo meses', readonly=False)
    dias = fields.Date('Dias', required=False, size=4, help='Dias', readonly=False)
    diass = fields.Char('Dias', invisible=False, required=False, size=4, help='Anios', readonly=False)
    meses_id = fields.Many2one('meses', string="Codigo Meses")
    registro = fields.Many2many('control.horario.asistencia', string='REGISTRO ASISTENCIA', required=False)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.diass))
        return result

    @api.onchange('dias')
    def hfijadoentrada(self):
        try:
            print("Este es el anios  >> " + str(datetime.strptime(str(self.dias), '%Y-%m-%d').day))
            self.dias = datetime.strptime(str(datetime.strptime(str(self.dias), '%Y-%m-%d').day), '%d')
            print(self.dias)
            self.diass = str(datetime.strptime(str(self.dias), '%Y-%m-%d').day)
        except ValueError:
            print("Esto es un error")

    def agregar(self):
        print("Agregando")

class Crearhorario(models.Model):
    _name="crear.horario"
    _description=" Se crea los horarios a definir"
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo horario', readonly=False)
    horas = fields.Char('Horas',  required=False, readonly=False)
    fecha_entrada = fields.Char('Hora Entrada', default="00:00:00",required=False, readonly=False, select=True)
    modalida = fields.Char('Modalidad',required=False, readonly=False)
    fecha_salida_comida = fields.Char('Hora SC',default="00:00:00",required=False, readonly=False)
    fecha_entrada_comida = fields.Char('Hora EC',default="00:00:00",required=False, readonly=False)
    fecha_salida = fields.Char('Hora Salida',default="00:00:00",required=False, readonly=False)

    tiempog = fields.Char('Tiempo de Gracia',default="00:00:00",required=False, readonly=False)
    tiempomae1 = fields.Char('Atraso MaE',default="00:00:00",required=False, readonly=False)
    tiempoms1 = fields.Char('Atraso MiE',default="00:00:00",required=False, readonly=False)
    tiempomae2 = fields.Char('Atraso MEC ',default="00:00:00", required=False, readonly=False)
    tiempoms2 = fields.Char('Atraso MSC',default="00:00:00", required=False, readonly=False)

    tiempominides = fields.Char('Tiempo MiDCV', default="00:00:00",required=False, readonly=False)
    tiempomaxides = fields.Char('Tiempo MaDC', default="00:00:00",required=False, readonly=False)
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.modalida))
        return result

class Controlhorarioasistencia(models.Model):
    _name = 'control.horario.asistencia'

    _description = 'Gestion RRHH - Control Horario'
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo del empleado', readonly=False)
    persona = fields.Many2one('ges.rrhh.empleado', string='Selecionar Empleado', required=False)
    #HORARIO DE ENTRADA Y SUS VALIDACIONES
    #VARIABLES DE ENTRADA
    hfijadoe = fields.Char('Entrada F    ', default="00:00:00", required=False, readonly=False)
    fecha_entrada = fields.Char('Entrada M ', default="00:00:00", required=False, readonly=False)
    atrasoentra = fields.Char('Atraso E',  default="00:00:00", readonly=False,required=False)
    permisoa = fields.Char('Permiso', default="00:00:00",required=False, readonly=False)
    tiempoex= fields.Char('Tiempo Extra', default="00:00:00", required=False, readonly=False)
    tiempoga= fields.Char('Tiempo Garantia', default="00:00:00",required=False, readonly=False)
    tiempoatraso = fields.Char('Atraso real',default="00:00:00", required=False, readonly=False)

    #dias_id = fields.Many2one('dias', string="Codigo Dias")

    tiempoex= fields.Char('Tiempo Extra', default="00:00:00", required=False, readonly=False)
    contador = fields.Char('Contador',default="00:00:00", required=False, readonly=False)


# VARIABLES DE SALIDA COMIDA
    salida_comida_fijada = fields.Char('Salida  CF',  default="00:00:00", required=False, readonly=False)
    fecha_salida_comida = fields.Char('Salida CM', default="00:00:00", required=False, readonly=False, select=True)
    atrasoentrascf = fields.Char('Atraso SC',default="00:00:00", required=False, readonly=False)
    permisoascf = fields.Char('Permiso',default="00:00:00", required=False, readonly=False)
    tiempoexscf = fields.Char('Tiempo Extra',default="00:00:00", required=False, readonly=False)
    tiempogascf = fields.Char('Tiempo Garantia', required=False, readonly=False)
    tiempoatrasoscf = fields.Char('Atraso real',default="00:00:00", required=False, readonly=False)

    contadorscf = fields.Char('Contador', default="00:00:00",required=False, readonly=False)

    # VARIABLES DE ENTRADA COMIDA
    entrada_comidaf = fields.Char('Entrada CF',default="00:00:00", required=False, readonly=False)
    fecha_entrada_comida = fields.Char('Entrada CM',  default="00:00:00", required=False, readonly=False, select=True)
    atrasoentracomi = fields.Char('Atraso EC', default="00:00:00",required=False, readonly=False)
    permisoacomi = fields.Char('Permiso', default="00:00:00",required=False, readonly=False)
    tiempoexcomi = fields.Char('Tiempo Extra',default="00:00:00", required=False, readonly=False)
    tiempogacomi = fields.Char('Tiempo Garantia',default="00:00:00", required=False, readonly=False)
    tiempoatrasocomi = fields.Char('Atraso real',default="00:00:00", required=False, readonly=False)
    contadorcomi = fields.Char('Contador', default="00:00:00",required=False, readonly=False)

    #VARIABLES DE SALIDA LABORAL
    salida_fijada = fields.Char('Salida F',  default="00:00:00",  required=False, readonly=False)
    fecha_salida = fields.Char('Salida M',  default="00:00:00", required=False, readonly=False, select=True)
    atrasoentrascflabo = fields.Char('Atraso',default="00:00:00", required=False, readonly=False)
    permisoascflabo = fields.Char('Permiso', default="00:00:00",required=False, readonly=False)
    tiempoexscflabo = fields.Char('Tiempo Extra', default="00:00:00",required=False, readonly=False)
    tiempogascflabo = fields.Char('Tiempo Garantia',default="00:00:00", required=False, readonly=False)
    tiempoatrasoscflabo = fields.Char('Atraso real',default="00:00:00", required=False, readonly=False)
    contadorscflabo = fields.Char('Contador',default="00:00:00", required=False, readonly=False)

    @api.onchange('persona')
    def hfijadoentrada(self):
        try:

            #SE OBTIENE EL ID DE LA PERSONA SELECIONADA
            global codigop
            print("Este es codigo de >++++++++++++++++  "+str(codigop))
            self.persona = codigop
            print("valor de personas  "+str(self.persona))
            tiempoh = self.env['control.horario'].search([('personas', '=', int(self.persona))]).horarios
            print("Valor de tiempo horario  "+str(tiempoh))
            #SE OBTIENE LA HORA DE ENTRADA FIJADA
            self.hfijadoe = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).fecha_entrada)

            # SE PRESENTA LA SALIDA COMIDA
            self.salida_comida_fijada = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).fecha_salida_comida)

            # SE IMPRIMI LA HORA DE  TIEMPO GARANTIA
            self.tiempoga = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempog)

            # SE IMPRIMI LA HORA DE  ENTRADA DE COMIDA FIJADA
            self.entrada_comidaf = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).fecha_entrada_comida)

            # SE IMPRIMI LA HORA DE SALIDA  FIJADA
            self.salida_fijada = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).fecha_salida)

            #SE IMPRIME EL VALOR DE GARANTIAS
            htgracia1 = self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempog
            self.tiempogascf = str(htgracia1)
            self.tiempogacomi = str(htgracia1)
            self.tiempogascflabo = str(htgracia1)
        except ValueError:
            print("hola")
            raise ValidationError("El Empleado no tiene horario establecido ")


    @api.onchange('fecha_entrada')
    def ingreso(self):
        try:
            #  SE BUSCA EL HORARIO DEL SERVIDOR
            tiempoh = self.env['control.horario'].search([('personas', '=', int(self.persona))]).horarios
            # VARIABLE   DE TIEMPO MAXIMO DE ENTRADA
            maxima = datetime.strptime(str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempomae1),
                                       '%H:%M:%S')
            # VARIABLE DE TIEMPO GARANTIA
            self.tiempoga = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempog)
            # SE VALIDA SI EL MARCADO ES MENOR IGUAL AL FIJADO
            if datetime.strptime(str(self.fecha_entrada), '%H:%M:%S') <= datetime.strptime(str(self.hfijadoe),
                                                                                           '%H:%M:%S'):
                self.atrasoentra = "00:00:00"
                self.tiempoex = "00:00:00"
                self.tiempoatraso = "00:00:00"
                # SE RECUPERA EL TIEMPO MINIMO DE ENTRADA
                minimo = datetime.strptime(str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempoms1),
                                           '%H:%M:%S')
                #  SE RESTA EL TIEMPO  FIJADO MENOS EL MARCADO, OBTENIENDO EL ATRASO en   TIME 00:00:00
                atra = datetime.strptime(str(self.hfijadoe), '%H:%M:%S') - datetime.strptime(str(self.fecha_entrada),
                                                                                             '%H:%M:%S')
                # SE PREGUNTA SI EL ATRASO ES MENOR QUE EL HORA GARANTIA PARA OBTENER EL TIEMPO EXTRA
                if datetime.strptime(str(self.fecha_entrada), '%H:%M:%S') < datetime.strptime(
                        str(datetime.strptime(str(self.hfijadoe), '%H:%M:%S') - minimo), '%H:%M:%S'):
                    self.atrasoentra = "00:00:00"
                    self.tiempoatraso = "00:00:00"
                    self.permisoa = "00:00:00"
                    # VALOR DEL TIEMPO EXTRA
                    self.tiempoex = str(atra)

            else:
                # SE OBTIENE EL VALOR DEL ATRASO PARA CUANDO EL MARCADO SEA MAYOR AL FIJADO
                self.atrasoentra = str(
                    datetime.strptime(str(self.fecha_entrada), '%H:%M:%S') - datetime.strptime(str(self.hfijadoe),
                                                                                               '%H:%M:%S'))
                if datetime.strptime(str(self.atrasoentra), '%H:%M:%S') <= datetime.strptime(str(self.tiempoga),
                                                                                             '%H:%M:%S'):
                    self.atrasoentra = "00:00:00"
                elif datetime.strptime(str(self.atrasoentra), '%H:%M:%S') >= datetime.strptime(str(self.tiempoga),
                                                                                               '%H:%M:%S'):
                    self.tiempoga = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempog)
                    self.atrasoentra = str(self.atrasoentra)
                    self.tiempoatraso = "00:00:00"
                    self.tiempoex = "00:00:00"
                    self.permisoa = "00:00:00"
                    self.contador = str(self.atrasoentra)
                    # SE CONDICIONA SI EL ATRSO ES MAYOR AL MAXIMO ENTRADA
                if datetime.strptime(str(self.atrasoentra), '%H:%M:%S') > maxima:
                    # PERMISO DE ATRASO
                    self.permisoa = str(self.atrasoentra)
                    self.atrasoentra = "00:00:00"
                    self.tiempoatraso = "00:00:00"
                elif datetime.strptime(str(self.atrasoentra), '%H:%M:%S') > datetime.strptime(str(self.tiempoga),
                                                                                              '%H:%M:%S') and datetime.strptime(
                        str(self.atrasoentra), '%H:%M:%S') <= maxima:
                    self.tiempoatraso = str(self.atrasoentra)
                    self.contador = str(self.atrasoentra)
                    print("ESTE ES VALOR DE CONTADOR ENTRADA >> " + str(self.contador))
                if datetime.strptime(str(self.tiempoatraso), '%H:%M:%S') == datetime.strptime(str("00:00:00"),
                                                                                              '%H:%M:%S'):
                    self.contador = "00:00:00"
        except ValueError as e:
             print('Value Error')
                #self.contador = str(self.atrasoentra)



    @api.onchange('fecha_entrada_comida')
    def entradacomida(self):
        try:
            tiempoh = self.env['control.horario'].search([('personas', '=', int(self.persona))]).horarios
            # VARIABLE   DE TIEMPO MAXIMO DE ENTRADA
            ingresomaxi = self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempomae1

            maxima =  datetime.strptime(str(ingresomaxi), '%H:%M:%S')
            #variables de minimo salida
            minimo = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempoms1)
            # SE OBTIENE EL VALOR DEL ATRASO PARA CUANDO EL MARCADO SEA MAYOR AL FIJADO
            atra = datetime.strptime(str(self.fecha_entrada_comida), '%H:%M:%S') - datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S')
            self.atrasoentracomi =  str(datetime.strptime(str(self.fecha_entrada_comida), '%H:%M:%S') - datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S'))
            if datetime.strptime(str(self.fecha_entrada_comida),'%H:%M:%S')    <= datetime.strptime(str(self.entrada_comidaf),'%H:%M:%S'):
                self.atrasoentracomi = "00:00:00"
                self.tiempoexcomi = "00:00:00"
                self.tiempoatrasocomi = "00:00:00"
                #  SE RESTA EL TIEMPO  FIJADO MENOS EL MARCADO, OBTENIENDO EL ATRASO en   TIME 00:00:00
                atra = datetime.strptime(str(self.entrada_comidaf),'%H:%M:%S') - datetime.strptime(str(self.fecha_entrada_comida),'%H:%M:%S')
                # SE PREGUNTA SI EL ATRASO ES MENOR QUE EL HORA GARANTIA PARA OBTENER EL TIEMPO EXTRA
                if datetime.strptime(str(self.fecha_entrada_comida), '%H:%M:%S') < datetime.strptime(str(datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S') - datetime.strptime(str(minimo),'%H:%M:%S')),'%H:%M:%S'):
                    self.atrasoentracomi = "00:00:00"
                    # VALOR DEL TIEMPO EXTRA
                    self.tiempoexcomi = str(atra)
                    self.tiempoatrascomio = "00:00:00"
                    self.permisoacomi = "00:00:00"

            else:
                self.tiempoatrasocomi = "00:00:00"
                self.tiempoexcomi = "00:00:00"
                self.permisoacomi = "00:00:00"
                # SE PREGUNTA SI EL ATRASO ES MAYOR QUE  TIEMPO MAXIMO DE ATRASO PARA PERMISO
                if datetime.strptime(str(self.atrasoentracomi),'%H:%M:%S') > maxima:
                    # PERMISO DE ATRASO
                    self.permisoacomi = str(
                        datetime.strptime(str("1900-01-01 " + str(self.atrasoentracomi)), '%Y-%m-%d %H:%M:%S').time())
                    self.atrasoentracomi = "00:00:00"
                    self.tiempoatrasocomi = "00:00:00"
                # SE PREGUNTA SI EL ATRASO ES MAYOR AL TIEMPO EXTRA Y TIEMPO EXTRAMENOR AL TIEMPO MAXIMO ATRASO
                elif datetime.strptime(str(self.atrasoentracomi),'%H:%M:%S') >= datetime.strptime(str(self.tiempogacomi),'%H:%M:%S') and datetime.strptime(str(self.atrasoentracomi),'%H:%M:%S') < maxima:
                    self.tiempoatrasocomi = str(self.atrasoentracomi)
                    self.contadorcomi =  str(self.atrasoentracomi)
                    print("ESTE ES VALOR DE CONTADOR DE SALIDA COMIDA "+str(self.contadorcomi))
                    timeList = [str(self.contador), str(self.contadorcomi)]
                    totalSecs = 0
                    for tm in timeList:
                        timeParts = [int(s) for s in tm.split(':')]
                        totalSecs += (timeParts[0] * 60 + timeParts[1]) * 60 + timeParts[2]
                    totalSecs, sec = divmod(totalSecs, 60)
                    hr, min = divmod(totalSecs, 60)
                    print("%d:%02d:%02d" % (hr, min, sec))


                if datetime.strptime(str(self.tiempoatrasocomi),'%H:%M:%S') == datetime.strptime(str("00:00:00"), '%H:%M:%S'):
                    self.contadorcomi = "00:00:00"
        except ValueError as e:
             print('Value Error')



    @api.onchange('fecha_salida_comida')
    def convertir(self):
        try:
            # SE IMPRIMIR EL TIEMPO MAXIMO  PARA ENTRAR de la comida
            tiempoh = self.env['control.horario'].search([('personas', '=', int(self.persona))]).horarios
            minimoentracomi = self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempomae2
            minimosalida = self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempoms2
            #VARIBLE DE TIEMPO DE GRACIA
            self.tiempoga = str(self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempog)
            #VARIABLE DE HORA ENTRADA
            self.tiempogascf = str(self.tiempoga)
            print("Valor de tiempo minimo >  "+str(minimosalida))
            # SE HACE LA PRIMERA PREGUNTA SI  M ES MAYOR O IGUAL A  FIJADO
            if datetime.strptime(str(self.fecha_salida_comida), '%H:%M:%S') >= datetime.strptime(str(self.salida_comida_fijada), '%H:%M:%S'):
                self.atrasoentrascf = "00:00:00"
                self.permisoascf = "00:00:00"
                self.tiempoexscf = "00:00:00"
                self.tiempoatrasoscf = "00:00:00"

                #  EL TIEMPO EXTRA ES  DE M - F
                self.tiempoexscf = str(datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S') - datetime.strptime(str(self.fecha_salida_comida),'%H:%M:%S'))

                #SE PRESENTA LA CONDICION DE SI TIEMMPO EXTRA  MAYOR AL MINIMO ENTRADA
                if datetime.strptime(str(self.tiempoexscf), '%H:%M:%S') > datetime.strptime(str(minimoentracomi),'%H:%M:%S'):
                    self.atrasoentrascf = "00:00:00"
                    self.tiempoexscf = "00:00:00"
                else:
                    self.tiempoexscf = str(datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S') - datetime.strptime(str(self.fecha_salida_comida),'%H:%M:%S'))
            else:
                comidas = datetime.strptime(str(self.salida_comida_fijada), '%H:%M:%S') - datetime.strptime(str(self.fecha_salida_comida),'%H:%M:%S')
                self.atrasoentrascf = str(comidas)
                self.tiempoexscf = "00:00:00"
                # SE PREGUNTA  HACE PREGUNTA PARA EL atraso
                if datetime.strptime(str(self.tiempogascf), '%H:%M:%S') <= datetime.strptime(str(comidas), '%H:%M:%S'):
                    self.tiempoatrasoscf = str(datetime.strptime(str(comidas), '%H:%M:%S').time())
                    self.contadorscf = str(self.atrasoentrascf)
                    timeList = [str(self.atrasoentra), str(self.contadorscf)]
                    totalSecs = 0
                    for tm in timeList:
                        timeParts = [int(s) for s in tm.split(':')]
                        totalSecs += (timeParts[0] * 60 + timeParts[1]) * 60 + timeParts[2]
                    totalSecs, sec = divmod(totalSecs, 60)
                    hr, min = divmod(totalSecs, 60)
                    print("Valor de contador > "+str(self.atrasoentra))
                    print("Vaor de contador de salida >" +str(self.contadorscf))
                    print("SE PRESETA LA SUMA DE LOS CONTADORES")
                    print("%d:%02d:%02d" % (hr, min, sec))


                else:
                    self.tiempoatrasoscf = "00:00:00"
                #if datetime.strptime(str(self.fecha_salida_comida), '%H:%M:%S') >= str(
                #        datetime.strptime(str(self.fecha_salida_comida), '%H:%M:%S') - datetime.strptime(
                #                str(self.salida_comida_fijada), '%H:%M:%S')):

            #if datetime.strptime(str(self.fecha_salida_comida), '%H:%M:%S') >= datetime.strptime(str(datetime.strptime(str(self.fecha_salida_comida), '%H:%M:%S') - datetime.strptime(str(self.salida_comida_fijada), '%H:%M:%S')), '%H:%M:%S')  :
            #    print("ULTMA CONDICION")
            # SE PREGUNTA SI  LA SALIDA COMIDA MARCADA ES MAYOR  SALIDA FIJADA , NO SE CONFIGURA ATRASO , TE = M -F

            # if datetime.strptime(str("1900-01-01 "+str(str(datetime.strptime(str(str(datetime.strptime(str(self.fecha_salida_comida),
            #                                                                                          '%Y-%m-%d %H:%M:%S').time())),'%H:%M:%S')
            #                                             -datetime.strptime("1900-01-01 05:00:00", '%Y-%m-%d %H:%M:%S')))),
            #                  '%Y-%m-%d %H:%M:%S') >=  datetime.strptime(str("1900-01-01 "+str(datetime.strptime(str(datetime.strptime(str(datetime.strptime(str(self.fecha_salida_comida),
            #                                                                                                                                                '%Y-%m-%d %H:%M:%S').time()),'%H:%M:%S') - datetime.strptime("1900-01-01 05:00:00", '%Y-%m-%d %H:%M:%S')),
            #                                                                                                   '%H:%M:%S') - datetime.strptime(str(str(datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S') - datetime.strptime(str(
            # datetime.strptime(str(datetime.strptime(str(self.fecha_salida_comida), '%Y-%m-%d %H:%M:%S').time()),
            #                   '%H:%M:%S') - datetime.strptime("1900-01-01 05:00:00", '%Y-%m-%d %H:%M:%S')),
            # '%H:%M:%S'))), '%H:%M:%S'))), '%Y-%m-%d %H:%M:%S')  :

            # self.tiempoexscf = str(datetime.strptime(str(datetime.strptime(str(datetime.strptime(str(self.fecha_salida_comida), '%Y-%m-%d %H:%M:%S').time()),'%H:%M:%S') - datetime.strptime("1900-01-01 05:00:00", '%Y-%m-%d %H:%M:%S')),'%H:%M:%S') - datetime.strptime(str(str(datetime.strptime(str(self.entrada_comidaf), '%H:%M:%S') - datetime.strptime(str(
            # datetime.strptime(str(datetime.strptime(str(self.fecha_salida_comida), '%Y-%m-%d %H:%M:%S').time()),
            #                  '%H:%M:%S') - datetime.strptime("1900-01-01 05:00:00", '%Y-%m-%d %H:%M:%S')),
            # '%H:%M:%S'))), '%H:%M:%S') )

        # ATRASO SALIDA ES MAYOR A MAXIMO SALIDA COMIDA , NO SE CONFIGURA ATRASO, SE REQUIERE JUSTIFICACION SE VA AL PERMISO
        except ValueError as e:
             print('Value Error')

    @api.onchange('fecha_salida')
    def tiempotrabajo(self):
        try:

            tiempoh = self.env['control.horario'].search([('personas', '=', int(self.persona))]).horarios
            # SE IMPRIMIR EL TIEMPO MAXIMO  PARA SALIR
            minimoentracomi = self.env['crear.horario'].search([('id', '=', int(tiempoh))]).tiempomae2
            # SE HACE LA PRIMERA PREGUNTA SI  M ES MAUYOR O IGUAL A  FIJADOsalida_fijada
            if datetime.strptime(str(self.fecha_salida),'%H:%M:%S') >= datetime.strptime(str(self.salida_fijada), '%H:%M:%S'):
                self.atrasoentrascflabo = "00:00:00"
                self.permisoascflabo = "00:00:00"
                self.tiempoexscflabo = "00:00:00"
                self.tiempoatrasoscflabo = "00:00:00"
                #  EL TIEMPO EXTRA ES  DE M - Fself.fecha_salida
                self.tiempoexscflabo = str(datetime.strptime(str(self.fecha_salida),'%H:%M:%S') - datetime.strptime(str(self.salida_fijada), '%H:%M:%S'))
                minientracomi = str(datetime.strptime(str(minimoentracomi),'%H:%M:%S'))
                if datetime.strptime(str(self.tiempoexscflabo), '%H:%M:%S') > datetime.strptime(str(minientracomi),'%H:%M:%S'):
                    self.atrasoentrascflabo = "00:00:00"
                else:

                    self.tiempoexscflabo = str(self.tiempoexscflabo)
            else:
                comidas = datetime.strptime(str(self.salida_fijada), '%H:%M:%S') - datetime.strptime(str(self.fecha_salida),'%H:%M:%S')
                self.atrasoentrascflabo = str(comidas)
                self.tiempoexscflabo = "00:00:00"
                # SE HACE PREGUNTA PARA EL atraso
                if datetime.strptime(str(self.tiempoexscflabo), '%H:%M:%S') <= datetime.strptime(str(comidas),'%H:%M:%S'):
                    self.tiempoatrasoscflabo = str(datetime.strptime(str(comidas), '%H:%M:%S'))
                else:
                    self.tiempoatrasoscflabo = "00:00:00"

        except ValueError as e:
            print('Value Error')


class Controlhorario(models.Model):
    _name = 'control.horario'
    _description = 'Gestion RRHH - Control Horario'
    codigo = fields.Char('Código', required=False, size=4, default=lambda self: compute_default_codigo(
        self, 4), help='Codigo del empleado', readonly=False)
    personas = fields.Many2one('ges.rrhh.personal', string='Empleado', required=False)
    horarios = fields.Many2one('crear.horario', required=False,readonly=False, select=True, string="SELECIONAR HORARIO")
    _sql_constraints=[
        ('personas_unico','unique(personas)', 'SOlo puede haber una persona igual')
    ]
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.personas))
        return result

    def crear_servidores(self, user):
        pla = self.env['ges.rrhh.personal'].search(
            [('codigo_empleado.nombres', '!=', 'False')])
        for i in pla:
            self.env['control.horario'].create({
                'personas':i.id
            })
            self.env.cr.commit()
        return pla


    @api.onchange('horarios')
    def obtener_fecha_empleado(self):
        self.horarios = self.horarios
        pla = self.env['ges.rrhh.personal'].search([('codigo_distributivo', '=', int(self.personas))]).codigo_empleado.fecha_ingreso
        cli = self.env['ges.rrhh.personal'].search([('codigo_distributivo', '=', int(self.personas))]).codigo_distributivo
        codigoser = self.env['servidores'].search([('servidores', '=', int(cli))]).id
        print("Se ejeucta primer metodo")
        #SE  PUEDE AGREGAR LAS FECHAS DE REGISTRO
        year1 = int(datetime.strptime(str(pla), '%Y-%m-%d').year)
        #int(datetime.strptime(str(pla), '%Y-%m-%d').month)
        month1 = int(8)
        day1 = int(datetime.strptime(str(pla), '%Y-%m-%d').day)
        # '%Y-%m-%d %H:%M:%S')
        # year2 = int(datetime.utcnow().year)
        year2 = int(2020)
        month2 = int(12)
        day2 = int(datetime.utcnow().day)
        self.diasHastaFecha(day1, month1, year1, day2, month2, year2,codigoser)

    def diasHastaFecha(self,day1, month1, year1, day2, month2, year2,codigoser):
        print("Se ejecuta metodo 2 ")
        if year1 == year2:
            # Función para calcular si un año es bisiesto o no
            def esBisiesto(year):
                return year % 4 == 0 and year % 100 != 0 or year % 400 == 0
            if esBisiesto(year1) == False:
                diasMes = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
            else:
                diasMes = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
            llevaYear = 0
            total = 0
            #SE GUARDA LA CANTIDAD DE MESES en 0
            Cantmes = [month1]
            # diasMes[month1] = diasMes[month1] - day1
            # SE AVANZA AL SIGUIENTE MES DEL MISMO AÑO
            i = month1 + 1
            llevaYear = diasMes[month1] - day1
            print("Valor de LLEvar  : ",llevaYear)
            if i < month2:
                while i < month2:
                    # SE AGREGA LOS DEMAS MESES
                    Cantmes.append(i)
                    # SE SUMA LOS DIAS  POR CADA MES
                    llevaYear = llevaYear + diasMes[i]
                    #EL VALOR DEL MES VIENE A SER EL  i
                    i = i + 1
                Cantmes.append(i)
                #SE IMPRIME EL TOTAL DE DIAS TRANCURRIDOS
                total = day2 + llevaYear
                #EN EL ULTIMO MES SE SETEA LOS DIAS HAS LA DIA ACTUAL
                resmes2 = diasMes[month2] - day2
                # diasMes[month2] =  day2
                total = total - resmes2
                #RESTO LOS DIAS TRANSCURIDOS EN EL ULTIMO MES
                print("se imprimer un mensaje")
                a =self.env['anios'].create({'codigo': str(compute_default_codigo(self, 4)), 'anioss': str(year1),'servidor_id': int(codigoser)})
                print(int(a))
                # # INSERCION DE MESES SEGUN EL CODIGO DE Anios
                print(Cantmes)

                for cranios in Cantmes:
                    iddia = self.env['meses'].create({'codigo': str(compute_default_codigo(self, 4)), 'mesess': str(cranios), 'anios_id': int(a)})
                    #se devuelve los dias del mes
                    cantdias = diasMes[cranios]
                    for i in range(1,cantdias):
                        print("NUmero de dias ? ")
                        print(i)
                        self.env['dias'].create({'codigo': str(compute_default_codigo(self, 4)), 'diass': str(i),'meses_id': int(iddia)})
                    print("Se ejecuta el insert de los meses")
                    # for diasm in diasMes:
                        # self.env['dias'].create({'codigo': str(compute_default_codigo(self, 4)), 'diass': str(diasm),
                        #                          'meses_id': int(id)})
                # return  a
                # return total




        #SE OBTIENE EL ID DEL AÑO




class Intermediafestivos(models.Model):
    _name = "intermedia.festivos"
    codigo = fields.Char('Código', required=True, help='Código', default=lambda self: compute_default_codigo(self,3), readonly=False)
    relacionhorarios = fields.Many2many('crear.horario',string='Horarios', required=False)

class Fechasfestivas(models.Model):
    _name = 'fechas.festivas'
    _description = 'Control de fechas festivas'
    #_rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código', default=lambda self: compute_default_codigo(self,3), readonly=False)
    fechafestiva = fields.Date(string='Dia Festivo',required=True, readonly=False, select=True)

    descripcion = fields.Char('Motivo Festivo', required=True, help='Descripcion del motivo  dia festivo')
    estado = fields.Boolean('Estado Recuperable', default=False, help='Estado Recuperable')
    fecharecuperable = fields.Date(invisible=True,string='Espera Fecha Recuperabe', required=False, select=False)
    horarios = fields.Many2many('crear.horario',string='Horarios', required=False)


class Fechasrecuperable(models.Model):
    _name = 'fechas.recuperable'
    _description = 'Control de fechas recuperables'
    #_rec_name = 'descripcion'
    codigo = fields.Char('Código', required=True, help='Código', default=lambda self: compute_default_codigo(self,3), readonly=False)
    fechaf = fields.Many2many('fechas.festivas',string="FECHAS FESTIVAS")
    fechar = fields.Datetime(required=False, readonly=False, select=True,string=" HORARIOS")


