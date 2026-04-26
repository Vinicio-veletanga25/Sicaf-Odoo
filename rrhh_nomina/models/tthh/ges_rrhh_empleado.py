# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models, tools
from datetime import date
import random


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class Empleado(models.Model):
    _name = 'ges.rrhh.empleado'
    _description = 'Gestion RRHH - Empleado'
    _rec_name = 'numero_identificacion'
    codigo = fields.Char('Código', required=True, size=4, default=lambda self: compute_default_codigo(
        self, 4), help='Codigo del empleado', readonly=True)
    numero_identificacion = fields.Char('Número de cédula/pasaporte', size=10,
                                        required=True, help='Informacion general: Numero de identificacion del empleado')
    tipo_identificacion = fields.Selection([('cedula', 'CÉDULA'), ('pasaporte', 'PASAPORTE')],
                                           string="Tipo de Identificación", required=True, help='Informacion general: Tipo de Identificación')
    numero_libreta_militar = fields.Char(
        'Número de libreta militar', help='Información general: Numero de libreta militar del empleado')
    nacionalidad = fields.Many2one('ges.rrhh.nacionalidad', required=True, string="Nacionalidad", help='Información General: Nacionalidad del empleado.',
                                   default=lambda self: self.env['ges.rrhh.nacionalidad'].search([('id', '=', 18)], limit=1))
    anios_residencia = fields.Integer(
        'Años de residencia', help='Información general: En caso de ser diferente a la Ecuatoriana, especificar los años de residencia que lleva en el pais.')
    apellidos = fields.Char('Apellidos', required=True,
                            help='Información general: Apellidos del empleado')
    nombres = fields.Char('Nombres', required=True,
                          help='Informacion general: Nombres del empleado')
    genero = fields.Selection([('f', 'FEMENINO'), ('m', 'MASCULINO'), ('lgbti', "LGBTI")],
                              'Género', required=True, help='Información General: Genero del empleado')
    fotografia = fields.Binary(
        'Fotografía', required=True, help='Información General: Fotografía del empledo')
    fecha_nacimiento = fields.Date('Fecha de Nacimiento', required=True,
                                   help='Información General: Fecha de nacimiento del empleado, ingresar en el siguiente formato dd/MM/yyyy')
    tipo_sangre = fields.Selection([('o-', 'O-'), ('o+', 'O+'), ('ab+', 'AB+'), ('b-', 'B-'), ('b+', 'B+'), ('a-', 'A-'),
                                    ('a+', 'A+'), ('ab-', 'AB-')], 'Tipo de sangre', required=True, help='Informacion general: Tipo de Sangre')
    edad = fields.Integer(
        'Edad', help='Información General: Edad del empleado')
    estado_civil = fields.Selection([('soltero', 'SOLTERO/A'), ('casado', 'CASADO/A'), ('viudo', 'VIUDO/A'), ('divorciado', 'DIVORCIADO/A'), ('union_hecho',
                                                                                                                                              'UNION DE HECHO'), ('union_libre', 'UNION LIBRE')], 'Estado civil', default='soltero', help='Informacion general: Estado civil del empelado', required=True)
    tipo_identificacion_conyuge = fields.Selection([('cedula', 'CÉDULA'), ('pasaporte', 'PASAPORTE')],
                                                   string="Tipo de Identificación", help='Información General: Tipo de Identificación Conyuge')
    numero_identificacion_conyuge = fields.Char(
        'Número de Identificación del Conyuge', size=10, help='Informacion general: Numero de identificacion del conyuge del empleado')
    apellidos_conyuge = fields.Char(
        'Apellidos del conyuge', help='Información general: Apellidos del o la conyuge del empleado')
    nombres_conyuge = fields.Char(
        'Nombres del conyuge', help='Información general: Nombres del o la conyuge del empleado')
    tipo_relacion = fields.Selection([('conviviente', 'CONVIVIENTE'), ('conyuge', 'CONYUGUE')],
                                     'Tipo de relacion', help='Información general: Tipo de relacion  del empleado con su conyugue')
    numero_hijos = fields.Integer('Numero de hijos del servidor/trabajador',
                                  help='Informacion general: Numero de los hijos  del empleado')
    discapacidad = fields.Selection([('s', 'SI'), ('n', 'NO')], 'Persona con discapacidad', default='n', required=True,
                                    help=' Informacion general: SI: si se trata de una persona con discapacidad, seleccionar tipo de discapacidad, detallar el porcentaje de discapacidad e ingresar el numero de carnet del conadis.')
    tipo_discapacidad = fields.Selection([('f', 'FÍSICA'), ('a', 'AUDITIVA'), ('v', 'VISUAL'), ('i', 'INTELECTUAL'), (
        'l', 'LENGUAJE')], 'Tipo de discapacidad', help='Informacion general: Tipo de discapacidad del empleado.')
    porcentaje = fields.Float('Porcentaje de discapacidad', digits=(
        2, 2), help='Informacion general: Porcentaje de dicapacidad, Ej: 50.0')
    carnet_conadis = fields.Char(
        'Número de carnet conadis', help='Informacion general: Numero de carnte del conadis')
    fecha_ingreso = fields.Date('Fecha de ingreso',
                                help='Información general: La ultima fecha de ingreso a al institucion, es decir, la fecha desde la que no haya perdido la continuidad. Ingresar en formato dd/MM/yyyy', required=True)
    servidor_carrera = fields.Selection([('s', 'SI'), ('n', 'NO')], 'Servidor de carrera', required=True, default='n',
                                        help='Informacion general: SI: solo si ha recibido un certificado de "SERVIDOR DE CARRERA" por alguna entidad publica.')
    numero_reguistro = fields.Char(
        'Número de registro', help='Informacion general: Si posee el  "SERVIDOR DE CARRERA" ingresar el numero de registro')
    caucion = fields.Selection([('s', 'SI'), ('n', 'NO')], 'Necesita Caución', required=True, default='n',
                               help='Informacion general: SI: solo si necesita caución')
    etnia = fields.Selection([('indigena', 'INDÍGENA'), ('afrodecendiente', 'AFROECUATORIANO/AFRODECENDIENTE'), ('negro', 'NEGRO/A'), ('mulato', 'MULATO/A'), ('montubio', 'MONTUBIO/a'),
                              ('mestizo', 'MESTIZO/A'), ('blanco', 'BLANCO/A'), ('otro', 'OTRO/A')], 'Autoidentificación Étnica', required=True, help='Información General: Identificación étnica del empleado')
    nacionalidad_indigena = fields.Many2one(
        'ges.rrhh.nacionalidadindigena', string='Nacionalidad indigena', help='Informacion general: Nacionalidad indigena del empleado')
    telefono_convencional = fields.Char(
        'Teléfono Convencional', required=True, help='Información general: Telefono convencional del empleado')
    telefono_celular = fields.Char(
        'Teléfono Celular', required=True, help='Informacion general: Telefono celular del empleado')
    correo_electronico_institucional = fields.Char(
        'Correo Electrónico Institucional', required=True, help='Informacion general: Correo institucional   del empleado')
    correo_electronico_personal = fields.Char(
        'Correo Electrónico Personal', required=True, help='Informacion general: Correo personal del empleado')
    declaracion_ids = fields.One2many(
        'ges.rrhh.declaracionbienes', 'empleado_codigo', string=" Información de Declaración de Bienes", required=True)
    entidad_financiera_codigo = fields.Many2one(
        'ges.rrhh.entidadfinanciera', required=True, help='Información Entidad Financiera del empleado')
    tipo_cuenta = fields.Selection([('c.a', 'CUENTA DE AHORROS'), ('c.c', 'CUENTA CORRIENTE'), (
        'c.v', 'CUENTA VIRTUAL')], 'Tipo de cuenta', required=True, help='Información Bancaria del empleado')
    numero_cuenta = fields.Char(
        'Numero de Cuenta', required=True, help='Información Bancaria del empleado')
    informacion_ids = fields.One2many(
        'ges.rrhh.informacionacademica', 'empleado_codigo', string=" Información Académica", required=True)
    unidad_coordinadora = fields.Many2one('ges.cat.cen.unidadcordinadora', string='Unidad Coordinadora', required=True,
                                          help='Datos generales del personal: Selecionar ela unidad a la cual pertenece presupuestariamente el funcionario')
    unidad_gestora = fields.Many2one('ges.cat.cen.unidadgestion', string='Unidad Gestora', required=True,
                                     help='Datos generales del personal: Seleccionar el distrito de salud al que pertenece la unidad operativa')
    unidad_operativa = fields.Many2one('ges.cat.cen.unidadoperativa', string='Unidad Operativa',
                                       required=True, help='Datos generales del personal: Seleccionar la unidad operativa asignada')
    puesto_institucional = fields.Many2one(
        'ges.rrhh.cargo', required=True, string="Puesto Institucional")
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True, stored=False)
    jefe_inmediato = fields.Many2one(
        'ges.rrhh.planificacion', required=True, string="Cargo del Jefe Inmediato")
    regimen_laboral = fields.Selection([('losep', 'SERVICIO CIVIL PUBLICO (LOSEP)'), (
        'codigo_trabajo', 'CÓDIGO DEL TRABAJO'), ('loep', 'LOEP'), ('loes', 'LOES'), ('loei', 'LOEI')], 'Regimen Laboral', required=True, help='Datos generales del personal')
    modalidad_laboral = fields.Selection([('provisional', 'NOMBRAMIENTO PROVISIONAL'), ('plazo_fijo', 'NOMBRAMIENTO A PLAZO FIJO'), ('regular', 'NOMBRAMIENTO REGULAR'), ('eleccion_popular', 'NOMBRAMIENTO POR ELECCIÓN POPULAR'),  ('libre_remocion', 'NOMBRAMIENTO LIBRE NOMBRAMIENTO Y REMOCIÓN'), (
        'ocasional', 'CONTRATO DE SERVICIOS OCASIONALES'), ('colectivo', 'CONTRATO COLECTIVO'), ('indefinido', 'CONTRATO INDEFINIDO'), ('fijo', 'CONTRATO A PLAZO FIJO'), ('eventual', 'CONTRATO EVENTUAL')], 'Modalidad Laboral', required=True, help='Datos generales del personal')
    lugar_residencia = fields.Selection([('ciudad', 'EN LA CIUDAD'), (
        'fuera', 'FUERA DE LA CIUDAD')], 'Lugar de Residencia', required=True, help='Lugar de residencia')
    pais_residencia = fields.Many2one(
        'ges.cat.geo.pais', string='País', store=False,  required=True, help='Lugar de residencia', default=lambda self: self.env['ges.cat.geo.pais'].search([('id', '=', self.parroquia_residencia.canton_id.provincia_id.region_id.pais_id.id)]))
    provincia_residencia = fields.Many2one(
        'ges.cat.geo.provincia', string='Provincia',  required=True, store=False, help='Lugar de residencia', default=lambda self: self.env['ges.cat.geo.provincia'].search([('id', '=', self.parroquia_residencia.canton_id.provincia_id.id)]))
    canton_residencia = fields.Many2one(
        'ges.cat.geo.canton', string='Cantón', required=True, store=False, help='Lugar de residencia', default=lambda self: self.env['ges.cat.geo.canton'].search([('id', '=', self.parroquia_residencia.canton_id.id)]))
    parroquia_residencia = fields.Many2one(
        'ges.cat.geo.parroquia', string='Parroquia', required=True, help='Lugar de residencia')
    calle_principal_residencia = fields.Char(
        'Calle Principal', required=True, help='Lugar de residencia')
    calle_secundaria_residencia = fields.Char(
        'Calle Secundaria', required=True, help='Lugar de residencia')
    numero_residencia = fields.Char(
        'Número', required=True, help='Lugar de residencia')
    referencia_residencia = fields.Char(
        'Referencia', help='Lugar de residencia', required=True)
    contacto_ids = fields.One2many(
        'ges.rrhh.contacto', 'empleado_codigo', string=" Contacto")
    capacitacion_ids = fields.One2many(
        'ges.rrhh.capacitacion', 'empleado_codigo', string=' Capacitación')
    trayectoria_ids = fields.One2many(
        'ges.rrhh.trayectorialaboral', 'empleado_codigo', string=" Trayectoría Laboral")
    evaluacion_ids = fields.One2many(
        'ges.rrhh.evaluaciondesempeno', 'empleado_codigo', string=" Evaluación de Desempeño")
    logro_ids = fields.One2many(
        'ges.rrhh.logro', 'empleado_codigo', string=" Logro")
    publicacion_ids = fields.One2many(
        'ges.rrhh.publicacion', 'empleado_codigo', string=" Publicación")
    patente_ids = fields.One2many(
        'ges.rrhh.patente', 'empleado_codigo', string=" Patente")
    usuario_id = fields.Many2one(
        'res.users', string="Usuario", required=False)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.numero_identificacion +
                           ' '+record.apellidos+' '+record.nombres))
        return result

    @api.model
    def create(self, values):
        res = super(Empleado, self).create(values)
        # clave = compute_password(self)
        # user = self.env['res.users'].create(
        #     {'active': 'true', 'login': res.correo_electronico_institucional, 'company_id': 1, 'partner_id': 1, 'password': clave})
        # res.usuario_id = user
        # self.env.cr.execute(
        #     "DELETE FROM res_groups_users_rel WHERE uid="+str(user.id)+";")
        # self.env.cr.commit()
        # self.env.cr.execute(
        #     "INSERT INTO res_groups_users_rel(gid,uid) VALUES("+str(9)+","+str(user.id)+"),("+str(1)+","+str(user.id)+");")
        # self.env.cr.commit()
        #mail_template = self.env.ref('rrhh_nomina.email_template_vali')
        #email_values = {'clave': clave, 'usuario': user}
        # mail_template.with_context(email_values).send_mail(
        #    res.id, email_values=None, force_send=True)
        return res

    def unlink(self):
        for record in self:
            self.env.cr.execute(
                "DELETE FROM res_users WHERE id="+str(record.usuario_id.id)+";")
            self.env.cr.commit()
        return super(Empleado, self).unlink()


def compute_password(self):
    chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!@£$%^&*().,?0123456789'
    password = ''
    for i in range(8):
        password += random.choice(chars)
    return password
