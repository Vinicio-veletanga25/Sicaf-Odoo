# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models

class Empleado(models.Model):
    _name = 'ges.rrhh.empleado'
    _description = 'Gestion - Recurso humanos - Nomina'
    #_rec_name = ''
    codigo = fields.Char('Codigo',required=True, size=4, default=lambda self: compute_default_codigo(self, 4), help='Codigo del empleado', readonly=True)
    numero_identificacion = fields.Char('Numero de cedula/pasaporte',size=10, required=True, help='Informacion general: Numero de identificacion del empleado')
    numero_libreta_militar = fields.Char('Numero de libreta militar', help='Informacion general: Numero de libreta militar del empleado')
    nacionalidad = fields.Char('Nacionalidad',required=True, help='Informacion general: Nacionalidad del empelado.')
    anios_residencia = fields.Integer('Años de residencia', help='Informacion general: En caso de ser diferente a la Ecuatoriana, especificar los años de residencia que lleva en el pais.')
    apellidos = fields.Char('Apellidos',required=True, help='Informacion general: Apellidos del empleado')
    nombres = fields.Char('Nombres',required=True, help='Informacion general: Nombres del empleado')
    genero = fields.Selection([('f', 'FEMENINO'), ('m', 'MASCULINO')], 'Genero', required=True, help='Informacion general: Genero del empleado')
    fotografia = fields.Binary('Fotografia',required=True, help='Informacion general: Fotografia del empledo')
    fecha_nacimiento = fields.Date('Fecha nacimiento',rquired=True, help='Informacion general: Fecha de nacimiento del empleado, ingresar en el siguiente formato dd/MM/yyyy')
    tipo_sangre = fields.Selection([('o-', 'O-'), ('o+', 'O+'), ('ab+', 'AB+'), ('b-', 'B-'), ('b+', 'B+'), ('a-', 'A-'), ('a+', 'A+'), ('ab-', 'AB-')], 'Tipo de sangre', help='Informacion general: ')
    edad = fields.Integer('Edad', help='Informacion general: Edad del empleado')
    estado_civil = fields.Selection([('soltero', 'Soltero/a'), ('casado', 'Casado/a'), ('viudo', 'Viudo/a'), ('divorciado', 'Divorciado/a'), ('union_hecho', 'Union de hecho'), ('union_libre', 'Union Libre')], 'Estado civil', help='Informacion general: Estado civil del empelado')
    numero_identificacion_conyuge = fields.Char('Numero de identificacion del conyuge',size=10, help='Informacion general: Numero de identificacion del conyuge del empleado')
    apellidos_conyuge = fields.Char('Apellidos del conyuge', help='Informacion general: Apellidos del o la conyuge del empleado')
    nombres_conyuge = fields.Char('Nombres del conyuge', help='Informacion general: Nombres del o la conyugel del empleado')
    tipo_relacion = fields.Selection([('conviviente', 'Conviviente'), ('conyuge', 'Conyuge')], 'Tipo de relacion', help='Informacion general: Tipo de relacion  del empleado con su conyugue')
    numero_hijos = fields.Integer('Numero de hijos del servidor/trabajador', help='Informacion general: Numero de los hijos  del empleado')
    discapacidad = fields.Selection([('s', 'SI'), ('n', 'NO')], 'Persona con discapacidad', required=True, help=' Informacion general: SI: si se trata de una persona con discapacidad, seleccionar tipo de discapacidad, detallar el porcentaje de discapacidad e ingresar el numero de carnet del conadis.')
    tipo_discapacidad = fields.Selection([('f', 'Fisica'), ('a', 'Auditiva'), ('v', 'Visual'), ('i', 'Intelectual'), ('l', 'Lenguaje')], 'Tipo de discapacidad', help='Informacion general: Tipo de discapacidad del empleado.')
    porcentaje = fields.Float('Porcentaje de discapacidad', digits=(2,2), help='Informacion general: Porcentaje de dicapacidad, Ej: 50.0')
    carnet_conadis = fields.Char('Numero de carnet conadis', help='Informacion general: Numero de carnte del conadis')
    fecha_ingreso = fields.Date('Fecha de ingreso a la institucion', help='Informacion general: La ultima fecha de ingreso a al institucion, es decir, la fecha desde la que no haya perdido la continuidad. Ingresar en formato dd/MM/yyyy')
    servidor_carrera = fields.Selection([('s', 'SI'), ('n', 'NO')], 'Servidor de carrera',required=True, help='Informacion general: SI: solo si ha recibido un certificado de "SERVIDOR DE CARRERA" por alguna entidad publica.')
    numero_reguistro = fields.Char('Numero de registro', help='Informacion general: Si posee el  "SERVIDOR DE CARRERA" ingresar el numero de registro')
    etnia = fields.Selection([('indigena', 'Indígena'), ('afrodecendiente', 'Afroecuatoriano/Afrodecendiente'), ('negro', 'Negro/a'), ('mulato', 'Mulato/a'), ('montubio', 'Montubio/a'), ('mestizo', 'Mestizo/a'), ('blanco', 'Blanco/a'), ('otro', 'Otro/a')], 'Autoidentificacion etnica', required=True, help='Informacion general: Identificacion etnica del empleado')
    nacionalidad_indigena = fields.Many2one('ges.rrhh.nacionalidadindigena', string='Nacionalidad indigena', help='Informacion general: Nacionalidad indigena del empleado')
    telefono_convencional = fields.Char('Telefono convencional', required=True, help='Informacion general: Telefono convencional del empleado')
    telefono_celular = fields.Char('Telefono celular', required=True, help='Informacion general: Telefono celular del empleado')
    correo_electronico_institucional = fields.Char('Correo electronico Institucional', required=True, help='Informacion general: Correo institucional  del empleado')
    correo_electronico_personal = fields.Char('Correo electronico personal', required=True, help='Informacion general: Correo personal del empleado')
    provincia_bien = fields.Many2one('ges.cat.geo.provincia', string='Provincia', required=True, help='Declaracion de bienes del empleado. Provincia')
    canton_bien = fields.Many2one('ges.cat.geo.canton', string='Canton', required=True, help='Declaracion de bienes del empleado. Canton')
    numero_notaria = fields.Char('Numero de notaria', help='Declaracion de bienes del empleado. Numero de notaria')
    direccion_notaria = fields.Char('Direccion de la notaria', help='Declaracion de bienes del empleado. Direccion de la notaria')
    fecha_declaracion_bienes = fields.Date('Fecha de declaracion de bienes', help='Declaracion de bienes del empleado. Fecha de declaracion de bienes')
    entidad_financiera_codigo = fields.Many2one('ges.rrhh.entidadfinanciera', required=True, help='Información Bancaria del empleado')
    tipo_cuenta = fields.Selection([('c.a', 'Cuenta de ahorros'), ('c.c', 'Cuenta corriente'), ('c.v', 'Cuenta Virtual')], 'Tipo de cuenta', required=True, help='Información Bancaria del empleado')
    numero_cuenta = fields.Char('Numero de cuenta', required=True, help='Información Bancaria del empleado')
    nivel = fields.Selection([('bachiller', 'Bachiller'), ('tercer_nivel', 'Tercer Nivel'), ('cuarto_nivel', 'Cuarto Nivel'), ('diplomado', 'Diplomado'), ('especializacion', 'Especializacion'), ('maestria', 'Maestria'), ('doctorado', 'Doctorado'), ('phd', 'PHD')], 'Nivel de instruccion', required=True, help='Informacion academica: Nivel de instruccion academica del empleado')
    titulo = fields.Char('Titulo Obtenido', required=True, help='Informacion academica: Titulo que el empleado a obtenido')
    area_conocimiento = fields.Char('Area de conocimiento', required=True, help='Informacion academica: Area de conocimiento del empleado')
    numero_registro = fields.Char('Numero de registro', required=True, help='Informacion academica: Numero de registro del titulo del empleado')
    institucion = fields.Char('Institucion', required=True, help='Informacion academica: Institucion donde el empleado obtuvo su titulo')
    pais = fields.Char('Pais', required=True, help='Informacion academica: Pais donde el empleado realizo su formacion academica')
    periodos = fields.Integer('Periodos aprobados', required=True, help='Informacion academica: Periodos que el empleado aprobo durante sus estudios')
    anios = fields.Integer('Años', required=True, help='Informacion academica: Total de años en las que el empleado estuvo recibiendo instruccion academica')
    semestre = fields.Char('Semetre', required=True, help='Informacion academica: Semestre ')
    unidad_coordinadora = fields.Many2one('ges.cat.cen.unidadcordinadora', string='Unidad Coordinadora', required=True, help='Datos generales del personal: Selecionar ela unidad a la cual pertenece presupuestariamente el funcionario')
    unidad_gestora = fields.Many2one('ges.cat.cen.unidadgestion', string='Unidad Gestora', required=True, help='Datos generales del personal: Seleccionar el distrito de salud al que pertenece la unidad operativa')
    unidad_operativa = fields.Many2one('ges.cat.cen.unidadoperativa', string='Unidad Operativa', required=True, help='Datos generales del personal: Seleccionar la unidad operativa asignada')
    puesto_institucional = fields.Char('Puesto Institucional', required=True, help='Datos generales del personal: Insertar el puesto institucional (Ej: ANALISTA DE TALENTO HUMANO, MEDICO, ETC)')
    grupo_ocupacional = fields.Char('Grupo Ocupacional', required=True, help='Datos generales del personal: Insertar el grupo ocupacional para el personal de Losep (ej: SERVIDOR PUBLICO 4) y para el personal de código de trabajo insertar el puesto institucional (ej: chfer, inspector sanitario, conserje, etc)')
    regimen_laboral = fields.Selection([('losep', 'SERVICIO CIVIL PUBLICO (LOSEP)'), ('codigo_trabajo', 'CÓDIGO DEL TRABAJO')], 'Regimen Laboral', required=True, help='Datos generales del personal')
    modalidad_laboral = fields.Selection([('regular', 'Nombramiento Regular'), ('provisional', 'Nombramiento Provisional'), ('ocasional', 'Contrato de servicios ocasionales'), ('colectivo', 'Contarto Colectivo'), ('indefinido', 'Contratro indefinido'), ('fijo', 'Contrato a plazo fijo'), ('eventual', 'Contrato Eventual')], 'Modalidad Laboral', required=True, help='Datos generales del personal')
    lugar_residencia = fields.Selection([('ciudad', 'En la ciudad'), ('fuera', 'Fuera de la ciudad')], 'Lugar de residencia', required=True, help='Lugar de residencia')
    pais_residencia = fields.Selection([('ec', 'Ecuador'), ('ot', 'Otro')], 'Pais', required=True, help='Lugar de residencia')
    provincia_residencia = fields.Many2one('ges.cat.geo.provincia', string='Provincia', required=True, help='Lugar de residencia')
    canton_residencia = fields.Many2one('ges.cat.geo.canton', string='Canton', required=True, help='Lugar de residencia')
    parroquia_residencia = fields.Many2one('ges.cat.geo.parroquia', string='Parroquia', required=True, help='Lugar de residencia')
    calle_principal_residencia = fields.Char('Calle Principal', required=True, help='Lugar de residencia')
    calle_secundaria_residencia = fields.Char('Calle Secundaria', required=True, help='Lugar de residencia')
    numero_residencia = fields.Char('Número', required=True, help='Lugar de residencia')
    referencia_residencia = fields.Char('Referencia', help='Lugar de residencia')

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.apellidos+''+record.nombres))
        return result


class Contacto(models.Model):
    _name = 'ges.rrhh.contacto'
    _description = 'Gestion - Recurso humanos - Nomina - Contacto'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, size=4, readonly=True, default=lambda self: compute_default_codigo(self,4), help='Contacto de Emergencia')
    empleado_codigo = fields.Many2one('ges.rrhh.empleado', string='Empleado', required=True, help='Contacto de Emergencia')
    apellidos = fields.Char('Apellidos', help='Contacto de Emergencia')
    nombres = fields.Char('Nombres', help='Contacto de Emergencia')
    parentesco = fields.Char('Parentesco', help='Contacto de Emergencia')
    telefono_convencional = fields.Char('Telefono Convencional', help='Contacto de Emergencia')
    telefono_celular = fields.Char('Telefono celular', help='Contacto de Emergencia')

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.apellidos+''+record.nombres))
        return result


class EntidadFinanciera(models.Model):
    _name = 'ges.rrhh.entidadfinanciera'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    nombre = fields.Char('Nombre', required=True)
    descripcion = fields.Char('Descripcion')

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.nombre))
        return result

class Planificacion(models.Model):
    _name = 'ges.rrhh.planificacion'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    nivel = fields.Char('Nivel')
    descripcion = fields.Char('Descripcion', required=True)

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.descripcion))
        return result

class Capacitacion(models.Model):
    _name = 'ges.rrhh.capacitacion'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    evento = fields.Char('Evento', required=True)
    tipo_capacitacion = fields.Many2one('ges.rrhh.tipocapacitacion', string='Tipo de Capacitacion', required=True)
    auspisiante = fields.Char('Auspisiante', required=True)
    duracion = fields.Integer('Duracion en horas', required=True)
    tipo_certificado = fields.Selection([('aprobacion', 'Aprobación'), ('asistencia', 'Asistemcia')], 'Tipo de Certificado', required=True)
    certificado = fields.Char('Certificado por', required=True)
    fecha_inicio = fields.Date('Fecha de Inicio', required=True)
    fecha_finalizacion = fields.Date('Fecha de Finalizacion', required=True)
    pais_codigo = fields.Char('Pais', required=True)
    empleado_codigo = fields.Many2one('ges.rrhh.empleado', string='Empleado', required=True)

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.evento))
        return result


class TipoCapacitacion(models.Model):
    _name = 'ges.rrhh.tipocapacitacion'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    descripcion = fields.Char('Descripción', required=True)

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.descripcion))
        return result

class NacionalidadIndigena(models.Model):
    _name = 'ges.rrhh.nacionalidadindigena'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
    descripcion = fields.Char('Descripcion', required=True)

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.descripcion))
        return result

class TrayectoriaLaboral(models.Model):
    _name = 'ges.rrhh.trayectorialaboral'
    #_rec_name = ''
    codigo = fields.Char('Codigo', required=True, size=4)
    tipo_institucion = fields.Char('Tipo de Institucion', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), help='Informacion de trayectoria laboral: tipo de institucion (ej: publica, privada, etc)')
    institucion = fields.Char('Institucion/Organización', required=True, help='Informacion de trayectoria laboral: nombre del a institucion')
    unidad_administrativa = fields.Char('Unidad Administrativa', required=True, help='Informacion de trayectoria laboral: Unidad administrativa')
    denominacion_puesto = fields.Char('Denominacion del Puesto', required=True, help='Informacion de trayectoria laboral')
    fecha_ingreso = fields.Date('Fecha de Ingreso', required=True, help='Informacion de trayectoria laboral: se debe ingresar con el siguiente formato dd/MM/yyyy')
    fecha_salida = fields.Date('Fecha de Salida', required=True, help='Informacion de trayectoria laboral: se debe ingresar con el siguiente formato dd/MM/yyyy')
    motivo_ingreso = fields.Many2one('ges.rrhh.motivo', string='Motivo de Ingreso', required=False)
    motivo_salida = fields.Many2one('ges.rrhh.motivo', string='Motivo de Salida', required=False)
    empleado_codigo = fields.Many2one('ges.rrhh.empleado', string='Empleado', required=True)

    @api.multi
    def name_get(self):
        result=[]
        for record in self:
            result.append((record.id, record.codigo+' '+record.institucion))
        return result

# class Motivo(models.Model):
#     _name = 'ges.rrhh.motivo'
#     #_rec_name = ''
#     codigo = fields.Char('Codigo', required=True, readonly=True, default=lambda self: compute_default_codigo(self,4), size=4)
#     descripcion = fields.Char('Motivo', required=True, help='Motivo del ingreso o salida')
#     tipo = fields.Selection([('i', 'INGRESO'), ('s', 'SALIDA')], 'Tipo de motivo', required=True, help='Especifica el tipo de motivo; (I) si se trata de Ingreso y (S) si s e trata de Salida')

#     @api.multi
#     def name_get(self):
#         result=[]
#         for record in self:
#             result.append((record.id, record.codigo+' '+record.descripcion))
#         return result

def compute_default_codigo(self, tam):
        listado = self.env[self._name].search([])
        numero = str(int(listado[-1].codigo if listado else '0') + 1)
        return numero.zfill(tam)