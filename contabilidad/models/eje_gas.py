# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

import datetime

from odoo import api, fields, models


class EjecucionGastos(models.Model):
    _name = 'eje.gas.ejecuciongastos'
    _description = 'Contabilidad - Clase de Ejecución de Gastos'
    #_rec_name = ''
    anio_ejercicio_id = fields.Many2one('con.gas.anioejercicio', string='Ejercicio', help='Año de Ejercicio')
    institucion = fields.Char('Institución', required=True, size=200)
    clase_rmg_id = fields.Many2one('con.gas.clasermg', string='Clase Gasto', help='Clase de Gasto')
    n_original = fields.Char('No. Original', required=True, size=10, default='000000')
    n_certificacion = fields.Selection([('15', '15'), ('16', '16')], string='No. Certificación', default='15')
    tipo_documento_respaldo = fields.Char('Tipo Documento Respaldo', required=True, size=200)
    clase_documento_respaldo = fields.Char('Clase Documento Respaldo', required=True, size=200)
    ruc_beneficiario = fields.Char('RUC Beneficiario', required=True, size=13)
    numero_documento_respaldo = fields.Char('No. Documento Respaldo', required=True, size=25)
    prestamo = fields.Char('Préstamo', required=True, size=10, default='000')
    donacion = fields.Char('Donación', required=True, size=10, default='000')
    colocacion = fields.Char('Colocación', required=True, size=10, default='000')
    banco = fields.Char('Banco', required=True, size=200, default='Banco Ejemplo')
    cuenta_origen = fields.Char('Cuenta origen', required=True, size=200, default='Cuenta Ejemplo')
    auxiliar = fields.Char('Auxiliar 03', required=True, size=30, default='0')
    cuenta_monetaria = fields.Selection([('15', '15'), ('16', '16')], string='Cuenta monetaria', default='15')
    fecha_real_ingreso = fields.Date(string='Fec. Real Ingreso', default=datetime.date.today())
    numero_referencia_deposito = fields.Char('No. Referencia Depósito', required=True, size=30, default='000')
    uod = fields.Char('UOD', required=True, size=30, default='000')
    monto_gasto = fields.Float('Monto Gasto', required=True, digits=(12, 3), default=0)
    monto_iva = fields.Float('Monto IVA', required=True, digits=(12, 3), default=0.12)
    monto_presupuestario = fields.Float('Monto Presupuestario', digits=(12, 3), required=True, default=0)
    deducciones = fields.Float('Deducciones', digits=(12, 3), required=True, default=0)
    monto_liquido_presupuestario = fields.Float('Monto Liquido Presupuestario', digits=(12, 3), required=True, default=0)


