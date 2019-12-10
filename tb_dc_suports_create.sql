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
select * from tb_suports_dc;