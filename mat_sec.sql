select * from tb_group where group_code = 'DC-927-T01.1';
select * from tb_group_item where group_id = 525106;
select * from tb_group_sub;
select * from tb_group inner join tb_group_item on tb_group.group_id = tb_group_item.group_id where group_code = 'DC-927-T01.1';
select * from tb_group inner join (tb_group_item inner join tb_material on tb_group_item.material_id = tb_material.material_id) 
on tb_group.group_id = tb_group_item.group_id where group_code = 'DC-927-T01.1';
select * from tb_material where material_code = "MCHPAC0J000";