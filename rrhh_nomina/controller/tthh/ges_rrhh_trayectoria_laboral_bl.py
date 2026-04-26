from ...models.tthh import ges_rrhh_trayectoria_laboral
from odoo import api, exceptions

class TrayectoriaLaboralController(ges_rrhh_trayectoria_laboral.TrayectoriaLaboral):

    @api.onchange('tipo_institucion')
    def _oc_tipo_institucion(self):
        print(self.tipo_institucion)
        sel = self.tipo_institucion
        if self.tipo_institucion and (sel == 'publica' or sel == 'privada'):
            self.tinstitucion_otro=False
