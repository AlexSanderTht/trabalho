use db_materials_andritz;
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
