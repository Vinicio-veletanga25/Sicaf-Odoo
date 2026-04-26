# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


class TipoProyecto(models.Model):
    _name = 'ges.cat.cue.tipoproyecto'
    _description = 'Gestion -  Catologo - Cuenta - Tipo Proyecto'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=1, help='Codigo')
    nombre = fields.Char('Nombre', required=True, help='Nombre')
    contabilidad = fields.Char('Contabilidad', required=True, help='Apellido Contable')
    
    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.nombre))
        return result


class Enlace(models.Model):
    _name = 'ges.cat.cue.enlace'
    _description = 'Gestion - Catologo -  Plan -  Enlace P - C'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=4, help='Codigo de la Provincia')
    contabilidad = fields.Char('Contabilidad', required=True, help='Descripción Contable')
    tipo_proyecto_id = fields.Many2one('ges.cat.cue.tipoproyecto', string='Tipo del Proyecto', required=True, help='Tipo del proyecto')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.contabilidad))
        return result


class TipoItem(models.Model):
    _name = 'ges.cat.cue.tipoitem'
    _description = 'Gestion -  Catologo - Iten - Tipo Iten'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=1, help='Codigo')
    nombre = fields.Char('Nombre', required=True, help='Nombre')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.nombre))
        return result


class Item(models.Model):
    _name = 'ges.cat.cue.item'
    _description = 'Gestion -  Catologo - Cuenta - Item'
    _parent_name = 'item_padre_id'
    _parent_order = 'codigo'
    _order = 'codigo'
    _parent_store = True
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripción')

    tipo_item_id = fields.Many2one('ges.cat.cue.tipoitem', string="Tipo Item")
    item_padre_id = fields.Many2one('ges.cat.cue.item', string='Item Padre', index=True, ondelete='restrict')
    parent_path = fields.Char(index=True)
    children_ids = fields.One2many('ges.cat.cue.item', 'item_padre_id', string='SubItems')
    restritiva = fields.Boolean('Restrictivo', help='Restrictivo')
    transaccional = fields.Boolean('Transaccional', help='Transaccional', default=True)

    _sql_constraints = [('cod_item_uk', 'unique(codigo)', 'Ya existe un item presupuestario con el codigo ingresado')]

    @api.onchange('item_padre_id')
    def cambio_item_padre(self):
        if self.item_padre_id:
            self.codigo = self.item_padre_id.codigo + "."

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class Cuenta(models.Model):
    _name = 'ges.cat.cue.cuenta'
    _description = 'Gestion -  Catologo - Cuenta - Cuenta Contable '
    _parent_name  = 'cuenta_padre_id'
    _parent_order  = 'codigo'
    _order = 'codigo'
    _parent_store  = True
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Codigo de la Cuenta Contable')
    descripcion = fields.Char('Descripción', required=True, help='Descripción de la Cuenta Contable')
    
    parent_path = fields.Char(index=True)
    cuenta_padre_id = fields.Many2one('ges.cat.cue.cuenta', string='Cuenta', help='Cuenta Contable', index=True, ondelete='restrict')
    children_ids = fields.One2many('ges.cat.cue.cuenta', 'cuenta_padre_id', string='SubCuentas')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class PlanCuenta(models.Model):
    _name = 'ges.cat.cue.plancuenta'
    _description = 'Gestion -  Catologo - Cuenta - Cuenta Enlace Item '
    _rec_name = 'cuenta_id'

    cuenta_id = fields.Many2one('ges.cat.cue.cuenta', string='Cuenta', help='Cuenta Principal')
    item_debito_id = fields.Many2one('ges.cat.cue.item', string='Item Debito', help='Item de Debito')
    item_credito_id = fields.Many2one('ges.cat.cue.item', string='Item Credito', help='Item Credito')
    enlace_id = fields.Many2one('ges.cat.cue.enlace', string='Enlace Presupuetario', help='Enlace Presupuestario')
    ambito_id = fields.Many2one('ges.cat.cen.ambito', string='Ambito')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.cuenta_id))
        return result


class Regla(models.Model):
    _name = 'ges.cat.cue.regla'
    _description = 'Gestion -  Catologo - Cuenta - Regla'
    #_rec_name = ''
    item_incremento_id = fields.Many2one('ges.cat.cue.item', string='Incremento', required=True, help='Incremento')
    item_decremento_id = fields.Many2one('ges.cat.cue.item', string='Decremento', required=True, help='Decremento')
    tipo = fields.Selection([
        ('MOD', 'MODIFICACION'),
        ('OTR', 'OTRO')], string='Tipo regla', requided=True)
    estado = fields.Boolean('Estado', default=True, help='Estado')


class TransaccionalidadSap(models.Model):
    _name = 'ges.cat.cue.transaccionalidadsap'
    _description = 'Gestion -  Catologo - Cuenta - Transaccionalidad SAP'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, help='Codigo')
    descripcion = fields.Char('Descripción', required=True, help='Descripcion')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class Sector(models.Model):
    _name = 'ges.cat.sect'
    _description = 'Gestion -  Catologo - Sectores'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=3, help='Codigo del Sector')
    descripcion = fields.Char('Descripción', required=True, help='Descripción del Sector')
    sector_padre_id = fields.Many2one('ges.cat.sect', string='Sector Padre', help='Sector Padre')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result

class FSP(models.Model):
    _name = 'ges.cat.fsp'
    _description = 'Gestion -  Catologo - Funcional -Sector Publico'
    _rec_name = 'codigo'
    codigo = fields.Char('Código', required=True, size=3, help='Codigo funcional del sector publico')
    descripcion = fields.Char('Descripción', required=True, help='Descripción funcional del sector publico')

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result