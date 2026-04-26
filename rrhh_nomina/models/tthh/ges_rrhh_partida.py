# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models
import datetime


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class Partida(models.Model):
    fecha_actual = datetime.datetime.now()
    _name = 'ges.rrhh.partida'
    _description = 'Gestion RRHH - Partida'
    _rec_name = 'codigo'
    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', compute='obtener_codigo',
                         readonly=True, store=True, help='Código')
    cargo_codigo = fields.Many2one(
        'ges.rrhh.cargo', string='Planificación', required=True)
    nombre_cargo = fields.Char(
        related='cargo_codigo.planificacion_codigo.nombre_cargo', store=False, readonly=True)
    nivel = fields.Char('COD', store=False, readonly=True,
                        default=lambda self: self._buscar_nivel())
    rmu_njs_min = fields.Float(
        related='cargo_codigo.planificacion_codigo.njs_codigo.rmu_min', store=False, readonly=False)
    rmu_sp_min = fields.Float(
        related='cargo_codigo.planificacion_codigo.sp_codigo.rmu_min', store=False, readonly=False)
    rmu_spa_min = fields.Float(
        related='cargo_codigo.planificacion_codigo.spa_codigo.rmu_min', store=False, readonly=False)
    rmu_sps_min = fields.Float(
        related='cargo_codigo.planificacion_codigo.sps_codigo.rmu_min', store=False, readonly=False)
    rmu_njs = fields.Float(
        related='cargo_codigo.planificacion_codigo.njs_codigo.rmu_max', store=False, readonly=False)
    rmu_sp = fields.Float(
        related='cargo_codigo.planificacion_codigo.sp_codigo.rmu_max', store=False, readonly=False)
    rmu_spa = fields.Float(
        related='cargo_codigo.planificacion_codigo.spa_codigo.rmu_max', store=False, readonly=False)
    rmu_sps = fields.Float(
        related='cargo_codigo.planificacion_codigo.sps_codigo.rmu_max', store=False, readonly=False)
    servidor = fields.Boolean(
        related='cargo_codigo.servidor_carrera', store=False, readonly=True)
    rmu_sueldo = fields.Float('RMU', default=0.0)
    rmu_sueldo_anual = fields.Float('RAU', default=0.0)
    # documento = fields.Binary('Documento', required=False, help='En caso de existir una anomalia.')
    anio = fields.Integer(
        'Año', default=fecha_actual.year, group_operator=False)
    # cantidad = fields.Integer(
    #     related='cargo_codigo.planificacion_codigo.numero_cargos', string="# Cargos", store=True, readonly=True)
    presupuesto_id = fields.Many2one(
        'pre.presupuesto', string='Item Presupuestario', required=True, readonly=True)
    item = fields.Many2one(
        related='presupuesto_id.item_id', store=True, readonly=True)
    centro_gestor = fields.Many2one(
        related='presupuesto_id.partida_id.centro_gestor_id.centro_gestor_id', store=False, readonly=True)
    nominal = fields.Char('Nominal', required=True)
    presupuesto = fields.Monetary(
        related='presupuesto_id.valor_codificado', store=False, readonly=True)
    historial_presupuesto = fields.Monetary(
        'Saldo Presupuestario', store=True, readonly=True, group_operator=False)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo+' ' +
                           record.cargo_codigo.planificacion_codigo.nombre_cargo))
        return result

    def _compute_default_nominal(self, pos, tam=4):
        numero = str(len(pos) + 1)
        return numero.zfill(tam)

    def _obtener_lista(self):
        partidas = self.env['ges.rrhh.partida'].search(
            [('anio', '=', datetime.date.today().year)], order='item')
        cargos = self.env['ges.rrhh.cargo'].search(
            [('planificacion_codigo.njs_codigo', '!=', False), ('servidor_carrera', '=', False)])
        res = []
        for i in partidas:
            if i.cargo_codigo in cargos:
                res.append(i)
        return res

    def crear_partidas(self, user):
        pla = self.env['ges.rrhh.planificacion'].search(
            [('tipo', '=', 'cargo')])
        par = self.env['ges.rrhh.partida'].search([])
        res = False
        if not(par):
            for i in pla:
                for j in i.cargo_ids:
                    self._buscar_plan(i, j)
            res = True
        return res

    def _buscar_plan(self, i, j):
        nominal = "0000"
        item = self._buscar_item(i, j)
        if not(j.servidor_carrera) and i.njs_codigo:
            nominal = self._compute_default_nominal(self._obtener_lista())
        presupuesto_id = self.env['pre.presupuesto'].search(
            [('item_id.codigo', '=', item)])
        if presupuesto_id:
            sueldo = self._buscar_rmu_sueldo(i)
            sueldo_anual = sueldo*12
            if presupuesto_id.valor_codificado >= sueldo_anual:
                resta = presupuesto_id.valor_codificado-sueldo_anual
            else:
                mess = {
                    'title': 'Alerta Valor Presupuesto',
                    'type': 'info',
                    'message': 'El valor del presupuesto no cubre el cargo en cuestión'
                }
                return {'warning': mess}
            partida = self.env['ges.rrhh.partida'].create(
                {'cargo_codigo': j.id,
                 'rmu_sueldo': sueldo,
                 'rmu_sueldo_anual': sueldo_anual,
                 'historial_presupuesto': resta,
                 'presupuesto_id': presupuesto_id.id,
                 'nominal': nominal})
            self.env.cr.commit()
            distributivo = self.env['ges.rrhh.distributivo'].create(
                {'partida_codigo': partida.id,
                 'regimen_laboral': 'losep',
                 'decimo_tercero': sueldo_anual / 12,
                 'decimo_cuarto': 400,
                 'fondo_reserva': sueldo_anual * 0.833,
                 'aporte_patronal': sueldo_anual * 0.915,
                 'aporte_personal': sueldo_anual * 0.01,
                 'vacaciones': (sueldo_anual / 30) * 5})
            self.env.cr.commit()
            self.env['ges.rrhh.personal'].create(
                {'codigo_distributivo': distributivo.id})
            self.env.cr.commit()
        return item

    def _buscar_item(self, i, j):
        item = ''
        cg = i.centro_gestor.codigo  # no quitar
        proceso = i.proceso.codigo  # no quitar
        print(cg, proceso)  # no quitar
        if proceso in ['1.1', '1.3']:
            if i.njs_codigo or j.servidor_carrera:
                item = '51.01.05'
            elif i.sps_codigo:
                item = '51.01.06'
            elif not(j.servidor_carrera) and (i.sp_codigo or i.spa_codigo):
                item = '51.05.10'
        elif proceso == '1.2' and not(i.es_centro_costos):
            if i.njs_codigo or j.servidor_carrera:
                item = '71.01.05'
            elif i.sps_codigo:
                item = '71.01.06'
            elif not(j.servidor_carrera) and (i.sp_codigo or i.spa_codigo):
                item = '71.05.10'
        elif proceso == '1.2' and i.es_centro_costos:
            if i.njs_codigo or j.servidor_carrera:
                item = '61.01.05'
            elif i.sps_codigo:
                item = '61.01.06'
            elif not(j.servidor_carrera) and (i.sp_codigo or i.spa_codigo):
                item = '61.05.10'
        return item

    def actualizar_partidas(self, user):
        partidas = self.env['ges.rrhh.partida'].search(
            [('anio', '=', datetime.date.today().year)], order='item')
        for record in partidas:
            print(record)
            print(record.presupuesto_id)
            print(record.presupuesto_id.valor)
        mess = {
            'title': 'Alerta Valor Presupuesto',
            'type': 'info',
                    'message': 'El valor del presupuesto no cubre el cargo en cuestión'
        }
        return {'warning': mess}

    @api.depends('anio', 'centro_gestor', 'item', 'nominal')
    def obtener_codigo(self):
        codigo = ''
        for record in self:
            if record.anio:
                codigo = str(record.anio)
            if record.centro_gestor:
                codigo += record.centro_gestor.codigo
            if record.item:
                codigo += record.item.codigo.replace('.', '')
            if record.nominal:
                codigo += record.nominal
            record.codigo = codigo
        return True

    @api.model
    def create(self, values):
        res = super(Partida, self).create(values)
        res.presupuesto_id.write(
            {'valor_codificado': (res.presupuesto_id.valor_codificado - res.rmu_sueldo_anual)})
        return res

    def _buscar_nivel(self):
        if self.cargo_codigo:
            if self.cargo_codigo.planificacion_codigo.njs_codigo:
                self.nivel = self.cargo_codigo.planificacion_codigo.njs_codigo.codigo
            elif self.cargo_codigo.planificacion_codigo.sp_codigo:
                self.nivel = self.cargo_codigo.planificacion_codigo.sp_codigo.codigo
            elif self.cargo_codigo.planificacion_codigo.spa_codigo:
                self.nivel = self.cargo_codigo.planificacion_codigo.spa_codigo.codigo
            elif self.cargo_codigo.planificacion_codigo.sps_codigo:
                self.nivel = self.cargo_codigo.planificacion_codigo.sps_codigo.codigo
        return self.nivel

    def _buscar_rmu_sueldo(self, res):
        rmu_sueldo = False
        if res.njs_codigo:
            rmu_sueldo = res.njs_codigo.rmu_max
        if res.sp_codigo:
            rmu_sueldo = res.sp_codigo.rmu_max
        if res.spa_codigo:
            rmu_sueldo = res.spa_codigo.rmu_max
        if res.sps_codigo:
            rmu_sueldo = res.sps_codigo.rmu_max
        return rmu_sueldo

    def unlink(self):
        for record in self:
            record.presupuesto_id.write(
                {'valor_codificado': (record.presupuesto_id.valor_codificado + record.rmu_sueldo_anual)})
        return super(Partida, self).unlink()

    def write(self, values):
        try:
            partida = self.env['ges.rrhh.partida'].search(
                [('codigo', '=', self.codigo)])
            if values['rmu_sueldo'] > partida.rmu_sueldo:
                res = self.presupuesto_id.valor_codificado - \
                    (values['rmu_sueldo_anual']-partida.rmu_sueldo_anual)
                self.presupuesto_id.write(
                    {'valor_codificado': res})
            else:
                res = self.presupuesto_id.valor_codificado + \
                    (partida.rmu_sueldo_anual-values['rmu_sueldo_anual'])
                self.presupuesto_id.write(
                    {'valor_codificado': res})
        except KeyError:
            pass
        return super(Partida, self).write(values)
