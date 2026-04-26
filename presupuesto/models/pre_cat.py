# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################
from odoo import fields, models, api


class ClaseTipoDocumento(models.Model):
    _name = 'pre.cat.clasetipodocumento'
    _description = 'Presupuesto - Catalago - Clase Documento'

    tipo_certificacion_id = fields.Many2one('pre.cat.tipocertificacion', string='Tipo certificacion', required=True,
                                            help='Tipo de Certificacion')
    tipo_documento_id = fields.Many2one('pre.cat.tipodocumento', string='Tipo documento', required=True,
                                        help='Tipo de Documento')
    clase_documento_id = fields.Many2one('pre.cat.clasedocumento', string='Clase documento', required=True,
                                         help='Clase de documento')

    _sql_constraints = [('cla_tip_doc_id_uk',
                         'unique(tipo_certificacion_id, tipo_documento_id, clase_documento_id)',
                         'Ya existe un registro con la union misma union de clase - tipo - documento')]


class TipoCertificacion(models.Model):
    _name = 'pre.cat.tipocertificacion'
    _description = 'Presupuesto - Catalago - Tipo Certificacion'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, uniquie=True, help='Código')
    descripcion = fields.Text('Descripción', help='Descripción')
    estado = fields.Boolean('Estado', required=True, default=True, help='Estado')

    _sql_constraints = [('tip_cer_cod_uk', 'unique(codigo)', 'Ya existe un tipo certificacion con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class TipoDocumento(models.Model):
    _name = 'pre.cat.tipodocumento'
    _description = 'Presupuesto - Catalago - Tipo Documento'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Text('Descripción', help='Descripción')
    estado = fields.Boolean('Estado', required=True, default=True, help='Estado')

    tipo_certificacion_ids = fields.Many2many('pre.cat.tipocertificacion', relation="pre_cat_clasetipodocumento",
                                              column1='tipo_documento_id', column2='tipo_certificacion_id')

    _sql_constraints = [('tip_doc_cod_uk', 'unique(codigo)', 'Ya existe un tipo documento con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class ClaseDocumento(models.Model):
    _name = 'pre.cat.clasedocumento'
    _description = 'Presupuesto - Catalago - Clase Documento'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Text('Descripción', help='Descripción')
    estado = fields.Boolean('Estado', required=True, default=True, help='Estado')

    tipo_certificacion_ids = fields.Many2many('pre.cat.tipocertificacion', relation="pre_cat_clasetipodocumento",
                                              column1='clase_documento_id', column2='tipo_certificacion_id')
    tipo_documento_ids = fields.Many2many('pre.cat.tipodocumento', relation="pre_cat_clasetipodocumento",
                                          column1='clase_documento_id', column2='tipo_documento_id')

    _sql_constraints = [('cla_doc_cod_uk', 'unique(codigo)', 'Ya existe una clase documento con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class TipoClase(models.Model):
    _name = 'pre.cat.tipoclase'
    _description = 'Presupuesto - Catalago - Tipo Clase'
    _rec_name = 'codigo'

    codigo = fields.Char('Código', required=True, help='Código')
    descripcion = fields.Text('Descripción', help='Descripción')
    estado = fields.Boolean('Estado', required=True, default=True, help='Estado')

    _sql_constraints = [('tip_cla_cod_uk', 'unique(codigo)', 'Ya existe un tipo clase con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' ' + record.descripcion))
        return result


class MedioReforma(models.Model):
    _name = "pre.cat.medioreforma"
    _description = 'Medio Reforma'
    _rec_name = 'codigo'

    codigo = fields.Char("Codigo", required=True)
    descripcion = fields.Text('Descripción', help='Descripción', required=True)
    clase_reforma_id = fields.Many2one("pre.cat.tipoclase", required=True)

    _sql_constraints = [('med_ref_cod_uk', 'unique(codigo)', 'Ya existe un medio reforma con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' - ' + record.descripcion))
        return result


class SubClaseReforma(models.Model):
    _name = "pre.cat.subclasereforma"
    _description = 'Sub Clase Reforma'
    _rec_name = 'codigo'

    codigo = fields.Char("Codigo", required=True)
    descripcion = fields.Text('Descripción', help='Descripción', required=True)
    medio_reforma_id = fields.Many2one("pre.cat.medioreforma", required=True)

    _sql_constraints = [('sub_cla_ref_cod_uk', 'unique(codigo)', 'Ya existe una subclase reforma con el mismo codigo')]

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.codigo + ' - ' + record.descripcion))
        return result
