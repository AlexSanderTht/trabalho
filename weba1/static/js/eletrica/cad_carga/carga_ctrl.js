
async function RetornaEquipOs(tipo){
    const osnum = get_storage_session("OSA1PRO");
    const area = get_storage_session('AREAA1PRO');

    let request = await $.ajax({
      url: "/app/eletrica/RetornaEquipOs/",
      method: "GET",
      data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOEQUIP': tipo}
    })
    return request
}

async function FillSearchFiled(TipoEquip){
    var Equip = ''
    if(TipoEquip === 'Motor'){
        Equip = 'MO';
    }else if(TipoEquip === 'Transformador'){
        Equip = 'TR';
    }else if(TipoEquip === 'Painel'){
        Equip = 'PN';
    }else{
        Equip = 'CA';
    }
    let InfoEquip = await RetornaEquipOs(Equip);
    let optionlist = []
    var EquipValues = ''
    for(var i = 0; i <InfoEquip.length;i++){
        EquipValues +=`${InfoEquip[i]['tb_eq_ele_tag']}\n`
    }

    document.getElementById(`Equip${TipoEquip}`).innerHTML = EquipValues

}