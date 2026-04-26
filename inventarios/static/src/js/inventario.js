
/*------------------------------
* Coloque aqui las funciones
*-------------------------------
*/
odoo.define('inv.cua.cuadre', function (require) {
    "use strict";
    var core = require('web.core');
    var ListController = require('web.ListController');
    var rpc = require("web.rpc");
    var session = require("web.session");
    var _t = core._t;
    ListController.include({
        renderButtons: function ($node) {
            this._super.apply(this, arguments);
            if (this.$buttons) {
                this.$buttons.find('.oe_action_button').click(this.proxy('btn_def'));
            }
        },
        btn_def: function () {
            var self = this
            var user = session.uid;
            var res;
            rpc.query({
                model: 'inv.cua.cuadre',
                method: 'accion',
                args: [[user], { 'id': user }],
            }).then(function(result){
                var bandera = ''
                bandera=result
                if (bandera == 'mes_invalido'){
                    res=result
                    self.do_notify("ADVERTENCIA","NO SE PUEDE GENERAR OTRO CUADRE PARA ESTE MES","true");
                }
                if (bandera == 'sin_periodo'){
                    res=result
                    self.do_notify("ADVERTENCIA","NO SE HA ESTABLECIDO UN PERIODO PARA EL CUADRE FISICO, SELECCIONE EN -> CUADRE FISICO -> CAMBIAR PERIODO","true");
                }
                if ((bandera != 'sin_periodo')&&(bandera != 'mes_invalido')&&(bandera != 'cuadre_valido')){
                    self.do_notify("ADVERTENCIA","SE ENCUANTRA FUERA DE LAS FECHAS HABLIES PARA REALIZAR EL CUADRE FISICO, FECHAS HABILES DEL: "+result+" ","true");
                }
                else{
                    self.trigger_up('reload');
                }
                
            });
            
        },        
    });
});

// def.then(function(){self._enableButtons();
//     if(attrs.close){self.trigger_up('close_dialog');
// }}).guardedCatch(this._enableButtons.bind(this));
// },
// _onCreate:function(){
//     this.createRecord();
// },
// _onDeleteRecord:function(){
//     this._deleteRecords([this.handle]);
// },_onDiscard:function(){this._discardChanges();
// },_onDuplicateRecord:function(){
//     var self=this;this.model.duplicateRecord(this.handle).then(function(handle){self.handle=handle;self._updateEnv();
//         self._setMode('edit');
//     });
// },_onEdit:function(){
//     this.mutex.getUnlockedDef().then(this._setMode.bind(this,'edit'));
// },_onEditedList:function(ev){
//     ev.stopPropagation();
//     if(ev.data.id){
//         this.model.save(ev.data.id,{savePoint:true});
//     }

