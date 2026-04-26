from odoo import api, fields, models


class SueldoBasico(models.Model):
    _name = 'ges.rrhh.sueldobasico'
    _description = 'Gestion RRHH - Sueldo Básico'
    _rec_name = 'codigo'
    codigo = fields.Char('Código',required=True, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo', readonly=True)
    descripcion = fields.Char('Descripción')
    rmu = fields.Float('Remuneración Mensual Unificada', default=0.0)

def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)