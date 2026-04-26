# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class TrayectoriaLaboral(models.Model):
    _name = 'ges.rrhh.trayectorialaboral'
    _description = 'Gestion RRHH - Trayectoria Laboral'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    tipo_institucion = fields.Selection([('publica', 'Pública'), ('privada', 'Privada'), ('mixta', 'Mixta')], default='publica', string='Tipo de Institución', required=True,
                                        help='Información de Trayectoria Laboral: Tipo de Institucion (ej: pública, privada, etc)')
    institucion = fields.Char('Institución', required=True,
                              help='Información de Trayectoria Laboral: Nombre de la Institución')
    unidad_administrativa = fields.Char(
        'Unidad Administrativa', required=True, help='Información de trayectoria laboral: Unidad administrativa')
    denominacion_puesto = fields.Char(
        'Denominación del Puesto', required=True, help='Información de trayectoria laboral')
    fecha_ingreso = fields.Date('Fecha de Ingreso', required=True,
                                help='Información de trayectoria laboral: se debe ingresar con el siguiente formato dd/MM/yyyy')
    fecha_salida = fields.Date('Fecha de Salida', required=True,
                               help='Información de trayectoria laboral: se debe ingresar con el siguiente formato dd/MM/yyyy')
    motivo_ingreso = fields.Many2one(
        'ges.rrhh.motivo', string='Modalidad Contractual', required=True)
    motivo_salida = fields.Many2one(
        'ges.rrhh.motivo', string='Motivo de Salida')
    activo = fields.Boolean('Trabajador Actual', default=False)
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' '+record.institucion))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
