use db_materials;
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
select * from tb_primary_suports where tb_psup_code like 'SPD114-8in-750-150%';
select tb_supdc_supplied, tb_supdc_code, tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_supdc_pt_desc, tb_supdc_eng_desc 
                from tb_primary_suports inner join (tb_rel_primary_suports_dc inner join tb_suports_dc 
                on tb_rel_primary_suports_dc.tb_rel_psup_supdc_supdc_fk = tb_suports_dc.tb_supdc_pk) 
                on tb_primary_suports.tb_psup_pk = tb_rel_primary_suports_dc.tb_rel_psup_supdc_psup_fk
                where tb_primary_suports.tb_psup_code like 'SAC102-8in%';

select tb_psup_weight from tb_primary_suports;
update tb_primary_suports set tb_psup_weight = round(tb_psup_weight, 2);