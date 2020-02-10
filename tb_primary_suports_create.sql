use db_materials_mapa;
create table tb_primary_suports(
	tb_psup_pk bigint auto_increment not null,
	tb_psup_code varchar(50) not null,
	tb_psup_pt_desc text,
	tb_psup_eng_desc text,
	tb_psup_h bigint,
	tb_psup_l bigint,
	tb_psup_weight double,
	tb_psup_dimension varchar(50),
	primary key (tb_psup_pk),
	unique (tb_psup_code)
)engine = MyISAM;
#alter table tb_primary_suports auto_increment=0;
#delete from tb_primary_suports;
select * from tb_primary_suports;
select * from tb_primary_suports where tb_psup_pt_desc = 'nan' or tb_psup_pt_desc = '-' or tb_psup_pt_desc is null;
select * from tb_primary_suports where tb_psup_eng_desc = 'nan' or tb_psup_eng_desc = '-' or tb_psup_eng_desc is null;
select * from tb_primary_suports where tb_psup_weight = 0 or tb_psup_weight is null;
select * from tb_primary_suports where tb_psup_code like 'SAG106-12in%';

select * from tb_material where material_code = 'MPEZZD16241';

select * from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id;
select material_code, material_long_desc, material_short_desc, material_weight, material_extra_1, family_name from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id;

use db_materials;
select * from tb_material;