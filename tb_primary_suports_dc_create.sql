use db_materials;
create table tb_rel_primary_suports_dc(
	tb_rel_psup_supdc_pk bigint auto_increment not null,
	tb_rel_psup_supdc_code varchar(50),
	tb_rel_psup_supdc_psup_fk bigint,
	tb_rel_psup_supdc_supdc_fk bigint,
	tb_rel_psup_supdc_size int unsigned,
	tb_rel_psup_supdc_quantity int unsigned,
	unique (tb_rel_psup_supdc_code),
	primary key (tb_rel_psup_supdc_pk),
	foreign key (tb_rel_psup_supdc_psup_fk) references tb_primary_suports(tb_psup_pk),
	foreign key (tb_rel_psup_supdc_supdc_fk) references tb_suports_dc(tb_supdc_pk)
)engine = MyISAM;
select * from tb_rel_primary_suports_dc;
select * from tb_rel_primary_suports_dc where 
                       tb_rel_psup_supdc_psup_fk = 1 and
                       tb_rel_psup_supdc_supdc_fk = 1;
select * from tb_rel_primary_suports_dc where 
                       tb_rel_psup_supdc_psup_fk = 1;
select * from tb_rel_primary_suports_dc where 
                       tb_rel_psup_supdc_supdc_fk = 1;