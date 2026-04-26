# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models, exceptions


class ServidorPublicoServicios(models.Model):
    _name = 'ges.rrhh.servidorpublicoservicios'
    _description = 'Gestion RRHH - Servidor Público de Servicios'
    _rec_name = 'codigo'
    codigo = fields.Char('Código SPS', required=True, size=5)
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True)
    grado = fields.Integer('Grado')
    rmu_min = fields.Float('RMU MINIMO', required=True)
    rmu_max = fields.Float('RMU MAXIMO', required=True)

    def name_get(self):
        result = []
        for res in self:
            result.append((res.id, res.codigo))
        return result


class NivelJerarquicoSuperior(models.Model):
    _name = 'ges.rrhh.niveljerarquicosuperior'
    _description = 'Gestion RRHH - Nivel Jerárquico Superior'
    _rec_name = 'codigo'
    codigo = fields.Char('Código NJS', required=True, size=5)
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True)
    grado = fields.Integer('Grado')
    rmu_min = fields.Float('RMU MINIMO', required=True)
    rmu_max = fields.Float('RMU MAXIMO', required=True)

    def name_get(self):
        result = []
        for res in self:
            result.append((res.id, res.codigo))
        return result


class ServidorPublicoApoyo(models.Model):
    _name = 'ges.rrhh.servidorpublicoapoyo'
    _description = 'Gestion RRHH - Servidor Público de Apoyo'
    _rec_name = 'codigo'
    codigo = fields.Char('Código SPA', required=True, size=5)
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True)
    grado = fields.Integer('Grado')
    rmu_min = fields.Float('RMU MINIMO', required=True)
    rmu_max = fields.Float('RMU MAXIMO', required=True)

    def name_get(self):
        result = []
        for res in self:
            result.append((res.id, res.codigo))
        return result


class ServidorPublico(models.Model):
    _name = 'ges.rrhh.servidorpublico'
    _description = 'Gestion RRHH - Servidor Público'
    _rec_name = 'codigo'
    codigo = fields.Char('Códig SP', required=True, size=5)
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True)
    grado = fields.Integer('Grado')
    rmu_min = fields.Float('RMU MINIMO', required=True)
    rmu_max = fields.Float('RMU MAXIMO', required=True)

    def name_get(self):
        result = []
        for res in self:
            result.append((res.id, res.codigo))
        return result


class Cargo(models.Model):
    _name = 'ges.rrhh.cargo'
    _description = 'Gestion RRHH - Cargo'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Cargo', required=True, size=4,
                         help='Código del Cargo', readonly=True)
    servidor_carrera = fields.Boolean('Servidor de Carrera', default=False)
    planificacion_codigo = fields.Many2one(
        'ges.rrhh.planificacion', string="Planificación", required=True, ondelete='cascade')
    nombre_cargo = fields.Char(
        related='planificacion_codigo.nombre_cargo', string="Cargo", readonly=True)

    def name_get(self):
        result = []
        for res in self:
            result.append(
                (res.id, res.codigo+' '+res.planificacion_codigo.nombre_cargo))
        return result


class Planificacion(models.Model):
    _name = 'ges.rrhh.planificacion'
    _description = 'Gestion RRHH - Planificación'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Planificación',
                         required=True, size=50, readonly=True)
    uo_codigo = fields.Many2one(
        'ges.cat.cen.unidadoperativa', string='Unidad Operativa')
    tipo = fields.Selection([('unidad', 'UNIDAD'), ('cargo', 'CARGO')],
                            'Tipo de Planificación', required=True, default='unidad')
    tipo_pla = fields.Selection([('uc', 'UNIDAD COORDINADORA'), ('ud', 'UNIDAD DE DIRECCIÓN'), ('uj', 'UNIDAD DE JEFATURA'), ('ue', 'UNIDAD DE ESPECIALIZACIÓN'), ('ua', 'UNIDAD DE ANÁLISIS'), ('uao', 'UNIDAD DE AUXILIAR DE OPERACIÓN')],
                                'Unidad', required=True, default='uc')
    descripcion = fields.Char('Descripción', required=True)
    centro_gestor = fields.Many2one(
        'ges.rrhh.planificacion', string='Centro Gestor', store=False, default=lambda self: self._calcular_datos())
    proceso = fields.Many2one(
        'ges.rrhh.planificacion', string='Proceso', store=False, default=lambda self: self._calcular_datos())
    proceso_codigo = fields.Char(
        related="proceso.codigo", string="Codigo del Proceso", readonly=True)
    nivel = fields.Many2one(
        'ges.rrhh.planificacion', string="Nivel", store=False, default=lambda self: self._calcular_datos())
    uc = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad Coordinadora", store=False, default=lambda self: self._calcular_datos())
    ud = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad de Dirección", store=False, default=lambda self: self._calcular_datos())
    uj = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad de Jefatura", store=False, default=lambda self: self._calcular_datos())
    ue = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad de Especialización", store=False, default=lambda self: self._calcular_datos())
    ua = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad de Análisis", store=False, default=lambda self: self._calcular_datos())
    uao = fields.Many2one(
        'ges.rrhh.planificacion', string="Unidad de Auxiliar de Operación", store=False, default=lambda self: self._calcular_datos())
    nivel_padre_id = fields.Many2one(
        'ges.rrhh.planificacion', index=True, ondelete='restrict')
    es_centro_costos = fields.Boolean('Centro de Costos', default=False)
    parent_path = fields.Char(index=True)
    children_ids = fields.One2many(
        'ges.rrhh.planificacion', 'nivel_padre_id', string='Unidades')
    numero_cargos = fields.Integer('Número de Cargos')
    nombre_cargo = fields.Char('Nombre del Cargo')
    es_jefe = fields.Boolean('Es Director/Jefe', default=False)
    es_uath = fields.Boolean('Es UATH', default=False)
    tipo_nivel = fields.Selection([('njs', 'NIVEL JERARQUICO SUPERIOR'), ('sp', 'SERVIDOR PUBLICO'), ('spa', 'SERVIDOR PUBLICO DE APOYO'), ('sps', 'SERVIDOR PUBLICO DE SERVICIOS')],
                                  'Tipo de Nivel', required=False)
    njs_codigo = fields.Many2one(
        'ges.rrhh.niveljerarquicosuperior', string='NJS')
    sp_codigo = fields.Many2one('ges.rrhh.servidorpublico', string='SP')
    spa_codigo = fields.Many2one('ges.rrhh.servidorpublicoapoyo', string='SPA')
    sps_codigo = fields.Many2one(
        'ges.rrhh.servidorpublicoservicios', string='SPS')
    cargo_ids = fields.One2many(
        'ges.rrhh.cargo', 'planificacion_codigo', string="Descripción de Cargos")

    def name_get(self):
        result = []
        for res in self:
            if self.env.context.get('display_name') == 'cargo':
                result.append((res.id, res.codigo +
                               ' '+str(res.nombre_cargo)))
            elif self.env.context.get('display_name') == 'nocargo':
                result.append((res.id, str(res.nombre_cargo)))
            else:
                result.append(
                    (res.id, res.codigo+' '+res.descripcion))
        return result

    def generar_planificacion(self, user):
        print("Generando Planificación")

    @api.model
    def create(self, values):
        pla = list(self.env['ges.rrhh.planificacion'].search(
            []).mapped('codigo'))
        if values['codigo'] in pla:
            self.codigo = False
            raise exceptions.Warning(
                "Validación Planificaciòn -> Ya existe un registro con este còdigo.")
        else:
            res = super(Planificacion, self).create(values)
            return res

    @api.onchange('tipo')
    def oc_validar_tipo(self):
        if self.tipo == 'cargo':
            self.numero_cargos = 1
        else:
            self.numero_cargos = 0
        if self.tipo == 'cargo' and self.tipo_pla == 'uc' and not(self._get_listado_unidades('uc')):
            self.tipo = 'unidad'
            self.tipo_pla = 'uc'
            return self._notificar('Validación!', 'No existen unidades coordinadora, cree una para crear cargos')
        elif self.tipo == 'cargo' and self.tipo_pla == 'ud' and not(self._get_listado_unidades('ud')):
            self.tipo = 'unidad'
            self.tipo_pla = 'ud'
            return self._notificar('Validación!', 'No existen unidades de dirección, cree una para crear cargos')
        elif self.tipo == 'cargo' and self.tipo_pla == 'uj' and not(self._get_listado_unidades('uj')):
            self.tipo = 'unidad'
            self.tipo_pla = 'uj'
            return self._notificar('Validación!', 'No existen unidades de jefatura, cree una para crear cargos')
        elif self.tipo == 'cargo' and self.tipo_pla == 'ue' and not(self._get_listado_unidades('ue')):
            self.tipo = 'unidad'
            self.tipo_pla = 'ue'
            return self._notificar('Validación!', 'No existen unidades de especialización, cree una para crear cargos')
        elif self.tipo == 'cargo' and self.tipo_pla == 'ua' and not(self._get_listado_unidades('ua')):
            self.tipo = 'unidad'
            self.tipo_pla = 'ua'
            return self._notificar('Validación!', 'No existen unidades de analisis, cree una para crear cargos')
        elif self.tipo == 'cargo' and self.tipo_pla == 'uao' and not(self._get_listado_unidades('uao')):
            self.tipo = 'unidad'
            self.tipo_pla = 'uao'
            return self._notificar('Validación!', 'No existen unidades de auxiliar de operación, cree una para crear cargos')
        self.tipo_nivel = False

    def _notificar(self, title, message):
        mess = {
            'title': title,
            'type': 'info',
            'message': message
        }
        return {'warning': mess}

    @ api.onchange('tipo_pla')
    def oc_tipo_pla(self):
        if self.tipo == 'unidad':
            self.nivel_padre_id = False
            self.es_centro_costos = False
            self.cargo_ids = False
            if self.tipo_pla == 'uc':
                self.nivel = False
            elif self.tipo_pla == 'ud':
                self.uc = False
                if not(self._get_listado_unidades('uc')):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades coordinadoras, si su organización no tiene cree una con el formato: SIN UNIDAD DE COORDINACIÓN')
            if self.tipo_pla == 'uj':
                self.ud = False
                if not(self._get_listado_unidades('ud')):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de dirección, si su organización no tiene cree una con el formato: SIN UNIDAD DE DIRECCIÓN')
            elif self.tipo_pla == 'ue':
                self.uj = False
                if not(self._get_listado_unidades('uj')):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de jefatura, si su organización no tiene cree una con el formato: SIN UNIDAD DE JEFATURA')
            if self.tipo_pla == 'ua':
                self.ue = False
                if not(self._get_listado_unidades('ue')):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de especialización, si su organización no tiene cree una con el formato: SIN UNIDAD DE ESPECIALIZACIÓN')
            elif self.tipo_pla == 'uao':
                self.ua = False
                if not(self._get_listado_unidades('ua')):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de analisis, si su organización no tiene cree una con el formato: SIN UNIDAD DE ANALISIS')
        if self.tipo == 'cargo':
            self.nivel_padre_id = False
            self.es_centro_costos = False
            if self.tipo_pla == 'uc':
                self.uc = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades coordinadoras, si su organización no tiene cree una con el formato: SIN UNIDAD DE COORDINACIÓN')
            elif self.tipo_pla == 'ud':
                self.ud = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de dirección, si su organización no tiene cree una con el formato: SIN UNIDAD DE DIRECCIÓN')
            if self.tipo_pla == 'uj':
                self.uj = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de jefatura, si su organización no tiene cree una con el formato: SIN UNIDAD DE JEFATURA')
            elif self.tipo_pla == 'ue':
                self.ue = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de especialización, si su organización no tiene cree una con el formato: SIN UNIDAD DE ESPECIALIZACIÓN')
            if self.tipo_pla == 'ua':
                self.ua = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades de analisis, si su organización no tiene cree una con el formato: SIN UNIDAD DE ANALISIS')
            elif self.tipo_pla == 'uao':
                self.uao = False
                if not(self._get_listado_unidades(self.tipo_pla)):
                    self.tipo = 'unidad'
                    self.tipo_pla = 'uc'
                    return self._notificar('Validación!', 'No existen unidades auxiliares de operacion, si su organización no tiene cree una con el formato: SIN UNIDAD AUXILIAR DE OPERACIÓN')

    def _get_listado(self, pla):
        return self.env[self._name].search(
            [('nivel_padre_id', '=', pla.id), ('nivel_padre_id', '!=', False)])

    def _get_listado_unidades(self, pla):
        listado = self.env[self._name].search(
            [('tipo_pla', '=', pla)])
        return listado

    @ api.onchange('nivel')
    def oc_nivel(self):
        if self.nivel:
            if self.tipo == 'unidad' and self.tipo_pla == 'uc':
                self.nivel_padre_id = self.nivel
                cod = str(len(self._get_listado(self.nivel))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.uc = False
            self.ud = False
            self.uj = False
            self.ue = False
            self.ua = False
            self.uao = False

    @ api.onchange('uc')
    def oc_uc(self):
        if self.uc:
            if self.tipo == 'cargo' and self.tipo_pla == 'uc':
                self.nivel_padre_id = self.uc
                cod = str(len(self._get_listado(self.uc))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            if self.tipo == 'unidad' and self.tipo_pla == 'ud':
                self.nivel_padre_id = self.uc
                cod = str(len(self._get_listado(self.uc))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.ud = False
            self.uj = False
            self.ue = False
            self.ua = False
            self.uao = False

    @ api.onchange('ud')
    def oc_ud(self):
        if self.ud:
            if self.tipo == 'cargo' and self.tipo_pla == 'ud':
                self.nivel_padre_id = self.ud
                cod = str(len(self._get_listado(self.ud))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            if self.tipo == 'unidad' and self.tipo_pla == 'uj':
                self.nivel_padre_id = self.ud
                cod = str(len(self._get_listado(self.ud))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.uj = False
            self.ue = False
            self.ua = False
            self.uao = False

    @ api.onchange('uj')
    def oc_uj(self):
        if self.uj:
            if self.tipo == 'cargo' and self.tipo_pla == 'uj':
                self.nivel_padre_id = self.uj
                cod = str(len(self._get_listado(self.uj))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            if self.tipo == 'unidad' and self.tipo_pla == 'ue':
                self.nivel_padre_id = self.uj
                cod = str(len(self._get_listado(self.uj))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.ue = False
            self.ua = False
            self.uao = False

    @ api.onchange('ue')
    def oc_ue(self):
        if self.uj:
            if self.tipo == 'cargo' and self.tipo_pla == 'ue':
                self.nivel_padre_id = self.ue
                cod = str(len(self._get_listado(self.ue))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            if self.tipo == 'unidad' and self.tipo_pla == 'ua':
                self.nivel_padre_id = self.ue
                cod = str(len(self._get_listado(self.ue))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.ua = False
            self.uao = False

    @ api.onchange('ua')
    def oc_ua(self):
        if self.ua:
            if self.tipo == 'cargo' and self.tipo_pla == 'ua':
                self.nivel_padre_id = self.ua
                cod = str(len(self._get_listado(self.ua))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            if self.tipo == 'unidad' and self.tipo_pla == 'uao':
                self.nivel_padre_id = self.ua
                cod = str(len(self._get_listado(self.ua))+1)
                self.codigo = str(
                    self.nivel_padre_id.codigo+'.'+cod.zfill(2))
            self.uao = False

    @ api.onchange('uao')
    def oc_uao(self):
        if self.tipo == 'cargo' and self.tipo_pla == 'uao':
            self.nivel_padre_id = self.uao
            cod = str(len(self._get_listado(self.uao))+1)
            self.codigo = str(
                self.nivel_padre_id.codigo+'.'+cod.zfill(2))

    @ api.onchange('numero_cargos')
    def _oc_cargos(self):
        if self.numero_cargos:
            tam = len(self.cargo_ids)
            res = False
            result = []
            if self.numero_cargos > tam:
                res = self.numero_cargos-tam
                for i in range(res):
                    cod = (i+1)+len(self.cargo_ids)
                    result.append((0, 0, {'codigo': str(cod).zfill(4)}))
                self.cargo_ids = result
            else:
                res = tam - self.numero_cargos
                self.cargo_ids = self.cargo_ids[:len(self.cargo_ids)-res]

    def _calcular_datos(self):
        if self.tipo == 'unidad':
            if self.tipo_pla == 'proceso':
                return self.nivel_padre_id
            elif self.tipo_pla == 'nivel':
                pro = self.nivel_padre_id
                cg = pro.nivel_padre_id
                self.proceso = pro
                return cg
            elif self.tipo_pla == 'uc':
                nivel = self.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                return cg
            elif self.tipo_pla == 'ud':
                uc = self.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                return cg
            elif self.tipo_pla == 'uj':
                ud = self.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                return cg
            elif self.tipo_pla == 'ue':
                uj = self.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                return cg
            elif self.tipo_pla == 'ua':
                ue = self.nivel_padre_id
                uj = ue.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                self.ue = ue
                return cg
            elif self.tipo_pla == 'uao':
                ua = self.nivel_padre_id
                ue = ua.nivel_padre_id
                uj = ue.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                self.ue = ue
                self.ua = ua
                return cg
        elif self.tipo == 'cargo':
            if self.tipo_pla == 'uc':
                uc = self.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                return cg
            elif self.tipo_pla == 'ud':
                ud = self.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                return cg
            elif self.tipo_pla == 'uj':
                uj = self.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                return cg
            elif self.tipo_pla == 'ue':
                ue = self.nivel_padre_id
                uj = ue.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                self.ue = ue
                return cg
            elif self.tipo_pla == 'ua':
                ua = self.nivel_padre_id
                ue = ua.nivel_padre_id
                uj = ue.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                self.ue = ue
                self.ua = ua
                return cg
            elif self.tipo_pla == 'uao':
                uao = self.nivel_padre_id
                ua = uao.nivel_padre_id
                ue = ua.nivel_padre_id
                uj = ue.nivel_padre_id
                ud = uj.nivel_padre_id
                uc = ud.nivel_padre_id
                nivel = uc.nivel_padre_id
                proceso = nivel.nivel_padre_id
                cg = proceso.nivel_padre_id
                self.proceso = proceso
                self.nivel = nivel
                self.uc = uc
                self.ud = ud
                self.uj = uj
                self.ue = ue
                self.ua = ua
                self.uao = uao
                return cg

    @ api.onchange('njs_codigo')
    def _validarNJS(self):
        if self.njs_codigo:
            self.sp_codigo = None
            self.spa_codigo = None
            self.sps_codigo = None

    @ api.onchange('sp_codigo')
    def _validarSP(self):
        if self.sp_codigo:
            self.njs_codigo = None
            self.spa_codigo = None
            self.sps_codigo = None

    @ api.onchange('spa_codigo')
    def _validarSPA(self):
        if self.spa_codigo:
            self.njs_codigo = None
            self.sp_codigo = None
            self.sps_codigo = None

    @ api.onchange('sps_codigo')
    def _validarSPS(self):
        if self.sps_codigo:
            self.njs_codigo = None
            self.sp_codigo = None
            self.spa_codigo = None
