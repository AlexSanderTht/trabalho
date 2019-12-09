use db_materials;
create table tb_suports_dc(
	tb_suports_dc_pk bigint auto_increment not null,
	tb_suports_dc_code varchar(50) not null,
	tb_suports_dc_weight double,
	tb_suports_dc_supplied varchar(10),
	tb_suports_dc_pt_desc text,
	tb_suports_dc_eng_desc text,
	primary key (tb_suports_dc_pk),
	unique (tb_suports_dc_code)
)engine = MyISAM;
select * from tb_suports_dc;