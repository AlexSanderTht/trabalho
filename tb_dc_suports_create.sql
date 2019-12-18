use db_materials;
create table tb_suports_dc(
	tb_supdc_pk bigint auto_increment not null,
	tb_supdc_code varchar(50) not null,
	tb_supdc_weight double,
	tb_supdc_supplied varchar(10),
	tb_supdc_pt_desc text,
	tb_supdc_eng_desc text,
	primary key (tb_supdc_pk),
	unique (tb_supdc_code)
)engine = MyISAM;
select * from tb_suports_dc where tb_supdc_code = 'DC002';

select * from tb_suports_dc where tb_supdc_pt_desc = 'nan' or tb_supdc_pt_desc = '-' or tb_supdc_pt_desc is null;
select * from tb_suports_dc where tb_supdc_eng_desc = 'nan' or tb_supdc_eng_desc = '-' or tb_supdc_eng_desc is null;
select * from tb_suports_dc where tb_supdc_supplied = 'nan' or tb_supdc_supplied = '-' or tb_supdc_supplied is null;
select * from tb_suports_dc;
update tb_suports_dc set tb_supdc_supplied = 'Assembled' where tb_supdc_supplied = 'ASSEMBLED';  