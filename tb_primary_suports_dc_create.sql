use db_materials;
create table tb_primary_suports_dc(
	tb_primary_suports_dc_pk bigint auto_increment not null,
	tb_primary_suports_dc_code varchar(50) not null,
	tb_primary_suports_dc_tb_primary_suports_fk bigint,
	tb_primary_suports_dc_size int unsigned,
	tb_primary_suports_dc_quantity int unsigned,
	tb_primary_suports_dc_weight double,
	tb_primary_suports_dc_supplied varchar(10),
	tb_primary_suports_dc_pt_desc text,
	tb_primary_suports_dc_eng_desc text,
	primary key (tb_primary_suports_dc_pk),
	unique (tb_primary_suports_dc_code),
	foreign key (tb_primary_suports_dc_tb_primary_suports_fk) references tb_primary_suports(tb_primary_suports_pk)
)engine = MyISAM;
alter table tb_primary_suports auto_increment=0;
delete from tb_primary_suports;
select * from tb_primary_suports_dc;