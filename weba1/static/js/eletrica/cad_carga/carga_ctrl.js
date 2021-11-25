
async function RetornaEquipOs(tipo){
    const osnum = get_storage_session("OSA1PRO");
    const area = get_storage_session('AREAA1PRO');

    let request = await $.ajax({
      url: "/app/eletrica/a1pro/RetornaEquipOs/",
      method: "GET",
      data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOEQUIP': tipo}
    })
    return request
}

async function FillSearchFiled(TipoEquip){

    ShowMenuCargas(TipoEquip);
    var Equip = ''
    if(TipoEquip === 'Motores'){
        Equip = 'MO';
    }else if(TipoEquip === 'Transformadores'){
        Equip = 'TR';
    }else if(TipoEquip === 'Paineis'){
        Equip = 'PN';
    }else{
        Equip = 'CA';
    }
    let InfoEquip = await RetornaEquipOs(Equip);
    console.log(InfoEquip)
    let optionlist = []
    var EquipValues = ''
    for(var i = 0; i <InfoEquip.length;i++){

        EquipValues +=`<option value=${InfoEquip[i]['tb_eq_ele_id']}> ${InfoEquip[i]['tb_eq_ele_tag']}</option>`
    }
    console.log(`${TipoEquip}SearchSelect`)
    document.getElementById(`${TipoEquip}SearchSelect`).innerHTML = EquipValues

}

function ShowMenuCargas(id_select){

    document.getElementById('Motores').hidden = true;
    document.getElementById('Transformadores').hidden = true;
    document.getElementById('Paineis').hidden = true;
    document.getElementById('CargaAuxiliar').hidden = true;
    document.getElementById(id_select).hidden = false;

}