


/*------------------------------
* Coloque aqui las funciones
*-------------------------------
*/
//define the odoo.define method


odoo.define('invoice.action_button', function (require) {
    "use strict";
    var core = require('web.core');
    var ListController = require('web.ListController');
    var rpc = require('web.rpc');
    var session = require('web.session');
    var _t = core._t;
    ListController.include({
        renderButtons: function ($node) {
            this._super.apply(this, arguments);
            if (this.$buttons) {
                this.$buttons.find('.my_btn_gen_ser').click(this.proxy('action_def_crears'));
            }
        },
        action_def_crears: function () {
            var self = this
            var user = session.uid;
            rpc.query({
                model: 'servidores',
                method: 'crear_servidores',
                args: [[user], { 'id': user }],
            }).then(function (res) {
                if (res == false) {
                    self.do_notify("Advertencia", "Ya hay creadas los servidores", true);
                } else {
                    self.trigger_up('reload');
                    console.log("LISTANDO");
                }
            }).catch(e => {
                console.log(e);
            });
        }
    });
});

odoo.define('invoice.action_button', function (require) {
    "use strict";
    var core = require('web.core');
    var ListController = require('web.ListController');
    var rpc = require('web.rpc');
    var session = require('web.session');
    var _t = core._t;
    ListController.include({
        renderButtons: function ($node) {
            this._super.apply(this, arguments);
            if (this.$buttons) {
                this.$buttons.find('.my_btn_gen_control').click(this.proxy('action_def_control'));
            }
        },
        action_def_control: function () {
            var self = this
            var user = session.uid;
            rpc.query({
                model: 'control.horario',
                method: 'crear_servidores',
                args: [[user], { 'id': user }],
            }).then(function (res) {
                if (res == false) {
                    self.do_notify("Advertencia", "Ya hay creadas los servidores", true);
                } else {
                    self.trigger_up('reload');
                    console.log("LISTANDO");
                }
                if (res == res) {
                    self.do_notify("Advertencia", "REPETIDOS", true);
                } else {
                    self.trigger_up('reload');
                    console.log("LISTANDO");
                }
            }).catch(e => {
                console.log(e);
            });
        }
    });
});



odoo.define('invoice.action_button', function (require) {
    "use strict";
    var core = require('web.core');
    var ListController = require('web.ListController');
    var rpc = require('web.rpc');
    var session = require('web.session');
    var _t = core._t;
    console.log(e);
    ListController.include({
        renderButtons: function ($node) {
            this._super.apply(this, arguments);
            if (this.$buttons) {
                this.$buttons.find('.my_btn_gen_anios').click(this.proxy('action_def_anios'));
            }
        },
        action_def_anios: function () {
              console.log("SI entro al boton ");
            var self = this
            var user = session.uid;
            rpc.query({
                model: 'servidores',
                method: 'crear_anios',
                args: [[user], { 'id': user }],
            }).then(function (res) {
                if (res == false) {
                    self.do_notify("Advertencia", "Ya hay creadas los Anios", true);
                } else {
                    self.trigger_up('reload');
                    console.log("LISTANDO");
                }
                if (res == res) {
                    self.do_notify("Advertencia", "REPETIDOS", true);
                } else {
                    self.trigger_up('reload');
                    console.log("LISTANDO");
                }
            }).catch(e => {
                console.log(e);
            });
        }
    });
});


