# -*- coding: utf-8 -*-
##############################################################################
#   SICAF - Copyright  2019
##############################################################################

from odoo import api, fields, models


def compute_default_codigo(self, tam):
    listado = self.env[self._name].search([])
    numero = str(int(listado[-1].codigo if listado else '0') + 1)
    return numero.zfill(tam)


class Patente(models.TransientModel):
    _name = 'ges.rrhh.wizard'
    _description = 'Gestion RRHH - Wizard'
    _rec_name = 'codigo'
    codigo = fields.Char('Cód. Wizard', required=True, readonly=True,
                         default=lambda self: compute_default_codigo(self, 4), size=4)
    periodo_id = fields.Many2one(
        'pre.periodo', string='Periodo', required=True)
    centro_gestor_id = fields.Many2one(
        'pre.centrogestor', string='Centro Gestor', required=True)

    # def name_get(self):
    #     result = []
    #     for record in self:
    #         result.append((record.id, record.codigo+' ' +
    #                        str(record.centro_gestor_id)))

    def generar(self):
        print(self.centro_gestor_id)
        print(self.periodo_id)
        # self.env['res.users'].create(
        #     {'id': 1, 'codigo': '1', 'descripcion': , 'partner_id': 1, 'password': clave})
        # self.env.cr.execute(
        #     """INSERT INTO ges_rrhh_planificacion (id,codigo,uo_codigo,descripcion,nivel_padre_id,es_centro_costos,parent_path,numero_cargos,nombre_cargo,es_jefe,es_uath,tipo_pla,tipo_nivel,njs_codigo,sp_codigo,spa_codigo,sps_codigo) VALUES
        #     (2,'1.1',NULL,'PROCESOS GOBERNANTES',1,false,'',NULL,
        #      '',false,false,'proceso','',NULL,NULL,NULL,NULL)
        #     ,(3,'1.1.1',NULL,'NIVEL DIRECTIVO',2,false,'',NULL,'',false,false,'nivel','',NULL,NULL,NULL,NULL)
        #     ,(4,'1.2',NULL,'PROCESOS SUSTANTIVOS',1,false,'',NULL,'',false,false,'proceso','',NULL,NULL,NULL,NULL)
        #     ,(5,'1.2.1',NULL,'NIVEL DIRECTIVO',3,false,'',NULL,'',false,false,'nivel','',NULL,NULL,NULL,NULL)
        #     ,(6,'1.2.2',NULL,'NIVEL OPERATIVO',3,false,'',NULL,'',false,false,'nivel','',NULL,NULL,NULL,NULL)
        #     ,(7,'1.3',NULL,'PROCESOS ADJETIVOS',1,false,'',NULL,'',false,false,'proceso','',NULL,NULL,NULL,NULL)
        #     ,(8,'1.3.1',NULL,'NIVEL DE ASESORÍA',4,false,'',NULL,'',false,false,'nivel','',NULL,NULL,NULL,NULL)
        #     ,(9,'1.3.2',NULL,'NIVEL DE APOYO',4,false,'',NULL,'',false,false,'nivel','',NULL,NULL,NULL,NULL)
        #     ;""")
        # self.env.cr.commit()
