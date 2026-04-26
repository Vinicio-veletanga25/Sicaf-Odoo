# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models

class Capacitacion(models.Model):
    _name = 'ges.rrhh.capacitacion'
    _description = 'Gestion RRHH - Capacitación'
    #_rec_name = ''
    codigo = fields.Char('Código', required=True, readonly=True, default=lambda self: compute_default_codigo(self,1), size=4)
    evento = fields.Char('Evento', required=True)
    tipo_capacitacion = fields.Many2one('ges.rrhh.tipocapacitacion', string='Tipo de Capacitación', required=True)
    auspisiante = fields.Char('Auspiciante', required=True)
    duracion = fields.Integer('Duración en horas', required=True)
    tipo_certificado = fields.Selection([('aprobacion', 'APROBACIÓN'), ('asistencia', 'ASISTENCIA')], 'Tipo de Certificado', required=True)
    certificado = fields.Char('Certificado por', required=True)
    fecha_inicio = fields.Date('Fecha de Inicio', required=True)
    fecha_finalizacion = fields.Date('Fecha de Finalización', required=True)
    pais_codigo = fields.Many2one('ges.cat.geo.pais', string='Pais', required=True, help='País donde recibio la capacitación.')
    empleado_codigo = fields.Many2one('ges.rrhh.empleado', string='Empleado', required=True)

    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.evento))
        return result

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)