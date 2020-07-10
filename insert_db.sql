use db_materials_mapa;
select * from tb_family;
select * from tb_material where material_long_desc like '%TUBO%';
select * from tb_material where length(material_code) = 15;
select * from tb_material where material_code = 'T3V119I1818V';
select * from tb_config;
select * from tb_privilege;
alter table tb_material modify column material_code varchar(15);
alter table tb_material drop index material_short_desc;

select * from tb_material where material_extra_1 = 'RCA12U0300025031' and material_code = 'RCA12U121031';
select * from tb_material where material_id = 241860;
<<<<<<< HEAD
=======

select * from tb_material where material_extra_1 = 'RCA12U0300025031';

select * from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id;
select material_code, material_long_desc, material_short_desc, material_weight, material_extra_1, family_name from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id;

select * from tb_material;

SELECT material_id, material_code, material_extra_1, COUNT(*) occurrences
FROM tb_material where material_extra_1 != '-' and material_extra_1 != ''
GROUP BY material_extra_1 HAVING COUNT(*) > 1;
>>>>>>> d908eba01c274f5a79a2f242179c424ba7e8281c
