"""
    Archivo de la creacion de modelos de compromiso

    :autor cmorocho
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from num2words import num2words

from odoo.addons.presupuesto.utils.constantes import COD_TIP_EGR
from odoo.addons.presupuesto.utils.model_utils import compute_default_codigo


class Comprometer(models.Model):
    _name = 'pre.cer.comprometer'
    _description = 'Presupuesto - Comprometer'
    _rec_name = 'descripcion'

    currency_id = fields.Many2one('res.currency', "Currency")
    codigo = fields.Char('Código', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 3), help='Código')
    numero = fields.Char('Numero', readonly=True, store=False, compute='obtener_numero')
    fecha = fields.Date('Fecha', required=True, default=fields.Date.today, help='Fecha emision')
    descripcion = fields.Text('Descripción', required=True, help='Descripción')
    certificacion_id = fields.Many2one('pre.certificacion', string="Certifciacion", required=True)
    centro_gestor_id = fields.Many2one('pre.periodocentrogestor', string='Centro gestor', store=False, required=True,
                                       help='Periodo del centro gestor',
                                       default=lambda self: self.certificacion_id.centro_gestor_id)

    # Atributos de clase
    clase_registro_id = fields.Many2one(related="certificacion_id.clase_rmg.clase_registro_id", string='Clase registro',
                                        store=False, help='Clase de registro')
    clase_movimiento_id = fields.Many2one(related="certificacion_id.clase_rmg.clase_modificacion_id",
                                          string='Clase movimiento', store=False, help='Clase de movimiento')
    clase_gasto_id = fields.Many2one(related='certificacion_id.clase_rmg.clase_gasto_id', string='Clase gasto',
                                     store=False, help='Clase de gasto')

    # Atributos de documento
    tipo_documento_id = fields.Many2one(related="certificacion_id.clase_tipo_documento_id.tipo_documento_id",
                                        string='Tipo documento', store=False, help='Tipo de Documento')
    clase_documento_id = fields.Many2one(related='certificacion_id.clase_tipo_documento_id.clase_documento_id',
                                         string='Clase documento', store=False, help='Clase de documento')
    documento_respaldo = fields.Char('Documento respaldo', required=True, help='Documento respaldo')

    # Atributos de orden de compra
    # oreden_compra_id = fields.Many2one('com.orden', string="Orden compra", required=True)
    # provedor_ruc = fields.Many2one(related='oreden_compra_id.proveedor_adjudicado_id.proveedor_id.ruc',
    #                                string='Proveedor ruc', store=False)
    # provedor_datos = fields.Many2one(related='oreden_compra_id.proveedor_adjudicado_id.proveedor_id.razon_social',
    #                                  string='Proveedor datos', store=False)
    valor_total = fields.Monetary('Valor Total', required=True, help='Valor Total')

    comprometido_ids = fields.One2many('pre.cer.comprometido', 'comprometer_id', string='Comprometer',
                                       help='Items Certificados', required=True)

    # Atributos de vista
    is_lleno = fields.Boolean(store=False, default=False)
    valor_total_texto = fields.Char(store=False, readonly=True, compute="total_en_texto")

    @api.depends('fecha', 'codigo')
    def obtener_numero(self):
        self.numero = ''
        for record in self:
            if record.fecha:
                record.numero += str(record.fecha.year) + ' - '
            if record.codigo:
                record.numero += record.codigo

    @api.depends('valor_total')
    def total_en_texto(self):
        for record in self:
            if record.valor_total:
                record.valor_total_texto = num2words(record.valor_total, lang='es').title().upper()
            else:
                record.valor_total_texto = False

    @api.onchange('certificacion_id')
    def cambio_certificacion(self):
        self.comprometido_ids = False
        if self.certificacion_id:
            certificados = []
            for certificado in self.certificacion_id.certificado_ids:
                if certificado.saldo_certificado > 0:
                    certificados.append((0, 0, {
                        'certificado_id': certificado,
                    }))
            self.comprometido_ids = certificados
            if not len(certificados):
                raise ValidationError("La certificacion no tiene certificados pendientes a comprometer")

    @api.onchange('centro_gestor_id')
    def cambio_centro_gestor(self):
        if self.centro_gestor_id:
            return {
                'domain': {
                    'certificacion_id': [('centro_gestor_id', '=', self.centro_gestor_id.id),
                                         ('tipo_presupuesto_id.codigo', '=', COD_TIP_EGR)]}
            }

    @api.onchange('comprometido_ids')
    def cambio_comprometido(self):
        for record in self:
            record.valor_total = 0
            for comprometido in record.comprometido_ids:
                record.valor_total += comprometido.valor_comprometido
            if record.valor_total > 0:
                record.total_en_texto()

    @api.constrains('comprometido_ids')
    def constraints_comprometidos(self):
        for record in self:
            if not len(record.comprometido_ids):
                raise ValidationError("No se puede comprometer sin agregar ningun certificado")
            for comprometido in record.comprometido_ids:
                if comprometido.valor_comprometido <= 0:
                    raise ValidationError("No se puede comprometer un certificado con un valor $0.00")
                elif comprometido.valor_comprometido > comprometido.saldo_certificado:
                    raise ValidationError("No se puede comprometer un certificado con un valor mayor al saldo por "
                                          "comprometer")

    @api.model
    def create(self, vals_list):
        vals_list['codigo'] = compute_default_codigo(self, 3)
        compromiso = super(Comprometer, self).create(vals_list)
        for comprometido in compromiso.comprometido_ids:
            certificado = comprometido.certificado_id
            certificado.update({
                'saldo_certificado': round(certificado.saldo_certificado - comprometido.valor_comprometido, 2)
            })
        # Retorna el compromiso
        return compromiso


class Comprometido(models.Model):
    _name = 'pre.cer.comprometido'
    _description = 'Presupuesto - Comprometido Certificado'
    _rec_name = 'certificado_id'

    currency_id = fields.Many2one('res.currency', "Currency")
    valor_comprometido = fields.Monetary('Valor compromatido', required=True, help='Valor')
    certificado_id = fields.Many2one('pre.certificado', string='Certificado', required=True,
                                     help='Partida certificada y comprometida')
    comprometer_id = fields.Many2one('pre.cer.comprometer', string='Comprometer', required=True,
                                     help='Comprometer Cabecera')

    # Atributos de vista
    cod_centro_gestor = fields.Char(related="certificado_id.cod_centro_gestor", store=False)
    cod_tipo_presupuesto = fields.Char(related="certificado_id.cod_tipo_presupuesto", store=False)
    cod_producto = fields.Char(related="certificado_id.cod_producto", store=False)
    cod_proyecto = fields.Char(related="certificado_id.cod_proyecto", store=False)
    cod_fondo = fields.Char(related="certificado_id.cod_fondo", store=False)
    cod_area_funcional = fields.Char(related="certificado_id.cod_area_funcional", store=False)
    cod_item = fields.Char(related="certificado_id.cod_item", store=False)
    cod_enlace_pc = fields.Char(related="certificado_id.cod_enlace_pc", store=False)
    denominacion_item = fields.Char(related="certificado_id.denominacion", store=False)
    saldo_certificado = fields.Monetary(related="certificado_id.saldo_certificado", store=True)

    # Atributos de calculo
    incorrecto = fields.Boolean(store=False)

    @api.onchange('valor_comprometido')
    def cambio_valor_comprometido(self):
        if self.valor_comprometido:
            if self.valor_comprometido <= 0.0:
                self.incorrecto = True
                return {
                    'warning': {'title': "Error de valor",
                                'message': "No se puede comprometer con un valor de $0.00",
                                'type': 'notification'},
                }
            elif self.valor_comprometido > self.certificado_id.saldo_certificado:
                self.incorrecto = True
                return {
                    'warning': {'title': "Error de valor",
                                'message': "El valor a comprometer es mayor al sado por comprometer del certificado",
                                'type': 'notification'},
                }
            else:
                self.incorrecto = False
