use db_materials_andritz;
select * from tb_family;
select * from tb_material where material_long_desc like '%TUBO%';
select * from tb_material where length(material_code) = 15;
select * from tb_material where material_code = 'T3V119I1818V';
select * from tb_config;
select * from tb_privilege;
alter table tb_material modify column material_code varchar(15);
alter table tb_material drop index material_short_desc;

select material_code from tb_material where material_extra_1 = '-';
SELECT 
    material_code, 
    material_extra_1, 
    COUNT(*) occurrences
FROM tb_material
where material_extra_1 != '-' and material_extra_1 != ''
GROUP BY
    material_extra_1
HAVING 
    COUNT(*) > 1;