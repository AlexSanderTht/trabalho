#group_id apartir do group_code
select group_id from tb_group where group_code = 'DC-925-T02.1';
#group_id dos subconjuntos apartir do group_id do pai
select tb_group_sub.group_id, sub_qty 
from tb_group inner join tb_group_sub 
on tb_group.group_id = tb_group_sub.sub_owner where tb_group.group_id = 525108;
#group_code do subconjunto apartir do group_id
select group_code from tb_group where group_id = 36;
#material_code apartir do group_id
select material_code, item_qty, material_unit, material_long_desc, material_dimension, family_name, material_weight 
from tb_group_item inner join (tb_material inner join tb_family 
on tb_material.family_id = tb_family.family_id) 
on tb_group_item.material_id = tb_material.material_id 
where group_id = 525108;
#Materiais do subconjunto
select material_code, item_qty, material_unit, material_long_desc, material_dimension, family_name, material_weight 
from tb_group_item inner join (tb_material inner join tb_family 
on tb_material.family_id = tb_family.family_id) 
on tb_group_item.material_id = tb_material.material_id 
where group_id = 36;