# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class AnioEjercicio(models.Model):
    _name = 'con.gas.anioejercicio'
    _description = 'Contabilidad - Anio de Ejercicio de las Clases de Registro'
    _rec_name = 'ejercicio'
    ejercicio = fields.Integer('Ejercicio', size=4, required=True, help='Año de ejercicio de la clase de registro')
    descripcion = fields.Text('Descripción', help='Descripción del año de ejercicio')


class ClaseRMG(models.Model):
    _name = 'con.gas.clasermg'
    _description = 'Contabilidad - Clases de Registro - Modificacion - Gasto'
    _rec_name = 'descripcion'

    descripcion = fields.Char('Descripción', required=True, size=100)
    restrictiva = fields.Selection([('S', 'S'), ('N', 'N')], string='Restrictiva', default='S', help='Valor de la restrictiva')
    comportamiento = fields.Selection([('I', 'I'), ('G', 'G')], string='Comportamiento', default='G', help='Valor del tipo de comportamiento')
    certifica_fondos = fields.Selection([('S', 'S'), ('N', 'N')], string='Certifica Fondos', default='S', help='Valor del tipo de certifica fondos')
    transferencia_gad = fields.Selection([('S', 'S'), ('N', 'N')], string='Transferencia GADs', default='S', help='Valor para Transferencia de GADs')
    aprueba_autoridad = fields.Selection([('S', 'S'), ('N', 'N')], string='Aprueba Autoridad', default='S', help='Valor para aprueba autoridad')
    control_ingresos = fields.Selection([('S', 'S'), ('N', 'N')], string='Control Ingresos', default='S', help='Valor para control de ingresos')
    estado = fields.Boolean('Estado', default=True, required=True, help='Estado')
    clase_registro_id = fields.Many2one('con.gas.claseregistro', string='Clase Registro', help='Clase Registro')
    clase_modificacion_id = fields.Many2one('con.gas.clasemodificacion', string='Clase Modificacion', help='Clase Modificacion')
    clase_gasto_id = fields.Many2one('con.gas.clasegasto', string='Clase Gasto', help='Clase Gasto')
    anio_ejercicio_ids = fields.Many2many('con.gas.anioejercicio', string='Año Ejercicio', required=True)
    #descripcion = fields.Text('Descripción',\
    #     help='Descripción de la clase de gasto',\
    #         related="clase_registro_id.description", store=True)

    @api.onchange('clase_registro_id', 'clase_modificacion_id', 'clase_gasto_id')
    def compute_descripcion(self):
        clase_registro = self.clase_registro_id.descripcion if self.clase_registro_id else ''
        clase_modificacion = self.clase_modificacion_id.descripcion if self.clase_modificacion_id else ''
        clase_gasto = self.clase_gasto_id.descripcion if self.clase_gasto_id else ''
        self.descripcion = clase_registro + ' ' + clase_modificacion + ' ' + clase_gasto


class ClaseRegistro(models.Model):
    _name = 'con.gas.claseregistro'
    _description = 'Contabilidad - Clases de Registro'
    _rec_name = 'clase_registro'
    clase_registro = fields.Char('Clase Registro', required=True, size=4, help='Clase de Registro')
    descripcion = fields.Text('Descripción', help='Descripción de la clase de registro')


class ClaseModificacion(models.Model):
    _name = 'con.gas.clasemodificacion'
    _description = 'Contabilidad - Clases de Modificacion'
    _rec_name = 'clase_modificacion'
    clase_modificacion = fields.Char('Clase de Modificacion', required=True, size=4, help='Clase de Modificacion')
    descripcion = fields.Text('Descripción', help='Descripción de la clase de modificacion')

    clase_registro_ids = fields.Many2many('con.gas.claseregistro', relation="con_gas_clasermg",
                                          column1='clase_modificacion_id', column2='clase_registro_id')


class ClaseGasto(models.Model):
    _name = 'con.gas.clasegasto'
    _description = 'Contabilidad - Clases de Gasto'
    _rec_name = 'clase_gasto'
    clase_gasto = fields.Char('Clase Gasto', required=True, size=4, help='Clase de Gasto')
    descripcion = fields.Text('Descripción', help='Descripción de la clase de gasto')

    clase_registro_ids = fields.Many2many('con.gas.claseregistro', relation="con_gas_clasermg",
                                          column1='clase_gasto_id', column2='clase_registro_id')
    clase_modificacion_ids = fields.Many2many('con.gas.clasemodificacion', relation="con_gas_clasermg",
                                              column1='clase_gasto_id', column2='clase_modificacion_id')
