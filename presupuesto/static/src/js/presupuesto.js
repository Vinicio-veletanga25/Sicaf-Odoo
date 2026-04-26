
    /*------------------------------
    * Coloque aqui las funciones
    *-------------------------------
    */

odoo.define('certificado.FormView', function (require) {
    'use strict';
    var core = require('web.core');
    var _lt = core._lt;

    function cambiarModalCertificads() {
        $('.modal-content .modal-header .modal-title')[0].textContent = _lt("ADD Presupuesto");
        let footer_button = $('.modal-content .modal-footer button');
        if (footer_button.length) {
            if (!$(footer_button.get(0)).hasClass("o_form_button_cancel")) {
                footer_button.get(0).innerText = _lt("Agregar");
            }
            $(footer_button.get(1)).css({'display': 'none'});
        }
    }


});

function cambiarModalInline(titulo="AGREGAR", nuevo=false) {
    let header_tittle = $('.modal-content .modal-header .modal-title').get(0)
    if (header_tittle){
        header_tittle.textContent = titulo;
    }
    let footer_button = $('.modal-content .modal-footer button');
    if (footer_button.length) {
        if (!$(footer_button.get(0)).hasClass("o_form_button_cancel")) {
            footer_button.get(0).innerText = "Agregar";
            footer_button.get(0).id = "btn-add-item"
        }
        if (nuevo){
             footer_button.get(1).innerText = "Agregar y nuevo";
        }else{
             $(footer_button.get(1)).css({'display': 'none'});
        }
    }
}

function agregarKeyEnterAction(nombre="", tittleModal="AGREGAR"){
    let field = $(`div.o_field_monetary[name="${nombre}"] > input`).get(0)
    console.log(field)
    $(field).on('keypress',function(e) {
        if(e.which == 13) {
            $(`#btn-add-item`).trigger('click')
        }
    });
}

function addButtonRowEvent(idButton="", nombreTabla="", indicador="",
                           estado=true){
    // Obtiene el booton add row
    $(`#${idButton}`).on('click', function (){
        // Activa el indicador de interfaz
        let field_check = $(`div.o_field_boolean[name="${indicador}"]>input`)
        if (field_check.length){
            field_check = field_check.get(0)
            if(estado && !field_check.checked){
                $(field_check).trigger('click')
            }else if(!estado && field_check.checked){
                $(field_check).trigger('click')
            }
        }
        // Activa el evento de la tabla principal oculta
        $(`div.o_field_one2many[name="${nombreTabla}"] .o_field_x2many_list_row_add > a`).trigger('click')
    })
}

function addButtonAddEvent(nombreTabla1="", nombreTabla2="", indicador=""){
    // Activa el indicador de interfaz
    let field_check = $(`div.o_field_boolean[name="${indicador}"]>input`).get(0)
    $('#btn-add-item').on('click', function () {
        if (field_check.checked) {
            // Activa el evento de la tabla principal oculta
            $(`div.o_field_one2many[name="${nombreTabla1}"] .o_field_x2many_list_row_add > a`).trigger('click')
        } else {
            $(`div.o_field_one2many[name="${nombreTabla2}"] .o_field_x2many_list_row_add > a`).trigger('click')

        }
    })
}