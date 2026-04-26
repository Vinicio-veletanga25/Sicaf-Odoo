from odoo import http
from odoo.http import request
from odoo.tools import safe_eval

class PrimerServicio(http.Controller):
    @http.route('/prueba', type='json', auth='public', csrf=False)
    def prueba(self, **kwargs):
        print("entro")
        res = {'resultado': kwargs.get('id', 1)}
        return res