from odoo import api, fields, models


class Distributivo(models.Model):
    _name = 'ges.rrhh.distributivo'
    _description = 'Gestion RRHH - Distributivo'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=5, default=lambda self: compute_default_codigo(
        self, 5), help='Codigo del distributivo', readonly=True)
    partida_codigo = fields.Many2one(
        'ges.rrhh.partida', string='Partida', required=True, ondelete="cascade")
    cargo = fields.Char(related='partida_codigo.cargo_codigo.planificacion_codigo.nombre_cargo',
                        string='Cargo', store=False, readonly=True)
    regimen_laboral = fields.Selection([('losep', 'SERVICIO CIVIL PUBLICO (LOSEP)'), (
        'codigo_trabajo', 'CÓDIGO DEL TRABAJO'), ('loep', 'LOEP'), ('loes', 'LOES'), ('loei', 'LOEI')], 'REG', required=True)
    njs = fields.Char(
        related='partida_codigo.cargo_codigo.planificacion_codigo.njs_codigo.codigo', store=False, readonly=False)
    sp = fields.Char(
        related='partida_codigo.cargo_codigo.planificacion_codigo.sp_codigo.codigo', store=False, readonly=False)
    spa = fields.Char(
        related='partida_codigo.cargo_codigo.planificacion_codigo.spa_codigo.codigo', store=False, readonly=False)
    sps = fields.Char(
        related='partida_codigo.cargo_codigo.planificacion_codigo.sps_codigo.codigo', store=False, readonly=False)
    nivel = fields.Char(related="partida_codigo.nivel", string='Nivel')
    item = fields.Many2one(related="partida_codigo.item",
                           string='Item Presupuestario', store=True, readonly=True)
    rmu_anual = fields.Float(
        related='partida_codigo.rmu_sueldo_anual', store=True, readonly=True)
    decimo_tercero = fields.Float('Décimo Tercer Sueldo')
    codigo_sueldo_basico = fields.Many2one(
        'ges.rrhh.sueldobasico', string='Sueldo Básico', store=False, readonly=False)
    decimo_cuarto = fields.Float('Décimo Cuarto Sueldo')
    fondo_reserva = fields.Float('Fondos de Reserva')
    aporte_patronal = fields.Float('Aporte Patronal')
    aporte_personal = fields.Float('Aporte Personal')
    vacaciones = fields.Float('Vacaciones')

    def name_get(self):
        result = []
        for record in self:
            result.append(
                (record.id, str(record.codigo)+' '+str(record.cargo)))
        return result


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)
