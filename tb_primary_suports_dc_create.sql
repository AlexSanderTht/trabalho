use db_materials;
create table tb_primary_suports_dc(
	tb_primary_suports_dc_pk bigint auto_increment not null,
	tb_primary_suports_dc_code varchar(50),
	tb_primary_suports_dc_tb_primary_suports_fk bigint,
	tb_primary_suports_dc_tb_suports_dc_fk bigint,
	tb_primary_suports_dc_size int unsigned,
	tb_primary_suports_dc_quantity int unsigned,
	unique (tb_primary_suports_dc_code),
	primary key (tb_primary_suports_dc_pk),
	foreign key (tb_primary_suports_dc_tb_primary_suports_fk) references tb_primary_suports(tb_primary_suports_pk),
	foreign key (tb_primary_suports_dc_tb_suports_dc_fk) references tb_suports_dc(tb_suports_dc_pk)
)engine = MyISAM;
select * from tb_primary_suports_dc;
select * from tb_primary_suports_dc where 
                       tb_primary_suports_dc_tb_primary_suports_fk = 3260 and
                       tb_primary_suports_dc_tb_suports_dc_fk = 9;