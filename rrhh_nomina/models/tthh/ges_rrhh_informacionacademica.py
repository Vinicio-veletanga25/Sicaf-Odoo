# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class InformacionAcademica(models.Model):
    _name = 'ges.rrhh.informacionacademica'
    _description = 'Gestion RRHH - Información Academica'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, default=lambda self: compute_default_codigo(
        self, 4), readonly=True, size=4)
    nivel = fields.Selection([('primaria', 'PRIMARIA'), ('secundaria', 'SECUNDARIA (BACHILLER)'), ('tercer_nivel', 'TERCER NIVEL'), ('diplomado', 'DIPLOMADO SUPERIOR (4to Nivel)'), ('especializacion', 'ESPECIALIZACIÓN (4to Nivel)'), (
        'maestria', 'MAESTRIA (4to Nivel)'), ('doctorado', 'DOCTORADO (Phd. 4to Nivel)')], 'Nivel de Instrucción', required=True, help='Información Académica: Nivel de instrucción académica del Empleado')
    titulo = fields.Char('Título Obtenido',
                         help='Información Académica: Titulo que el empleado a obtenido')
    titulo_po = fields.Char('Título A Obtener',
                            help='Información Académica: Título que el empleado esta por obtener')
    area_conocimiento = fields.Many2one('ges.rrhh.areaconocimiento', default=lambda self: self.subarea_conocimiento.area_id,
                                        help='Información Academica: Área de conocimiento del empleado')
    subarea_conocimiento = fields.Many2one('ges.rrhh.subareaconocimiento', string="Subárea de Conocimiento",
                                           help='Información Academica: Subárea de conocimiento del empleado')
    numero_registro = fields.Char('Nro. Registro Senescyt',
                                  help='Información Académica: Número de registro de la Senescyt del título del empleado')
    institucion = fields.Char('Institución', required=True,
                              help='Información Académica: Institución donde el empleado obtuvo su título')
    pais = fields.Many2one('ges.cat.geo.pais', string='País', required=True,
                           help='Informacion academica: Pais donde el empleado realizo su formacion academica')
    anios = fields.Integer(
        'Años', required=True, help='Información Académica: Total de años en las que el empleado estuvo recibiendo instruccion academica')
    semestre = fields.Char('Semestre', required=True,
                           help='Información Academica: Semestre')
    situacion_ps = fields.Selection(
        [('estudiante', 'ESTUDIANTE'),('graduado', 'GRADUADO')], string="Situación", default=False)
    situacion = fields.Selection(
        [('estudiante', 'ESTUDIANTE'), ('egresado', 'EGRESADO'), ('graduado', 'GRADUADO')], string="Situación", default=False)
    empleado_codigo = fields.Many2one(
        'ges.rrhh.empleado', string='Información Académica: Empleado', required=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo))
        return result

    @api.onchange('area_conocimiento')
    def _set_subareas(self):
        subareas = self.env['ges.rrhh.subareaconocimiento'].search(
            [('area_id', '=', self.area_conocimiento.id)]).mapped('codigo')
        domain = [('codigo', 'in', subareas)]
        return {'domain': {'subarea_conocimiento': domain}}

    @api.onchange('nivel')
    def _set_false(self):
        self.situacion = False


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
