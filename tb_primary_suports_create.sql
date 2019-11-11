use db_materials;
create table tb_primary_suports(
	tb_primary_suports_pk bigint auto_increment not null,
	tb_primary_suports_code varchar(50) not null,
	tb_primary_suports_pt_desc text,
	tb_primary_suports_eng_desc text,
	tb_primary_suports_l bigint,
	tb_primary_suports_h bigint,
	tb_primary_suports_weight double,
	tb_primary_suports_dimension varchar(50),
	primary key (tb_primary_suports_pk),
	unique (tb_primary_suports_code)
)engine = MyISAM;
alter table tb_primary_suports auto_increment=0;
delete from tb_primary_suports;
select * from tb_primary_suports where tb_primary_suports_code like '%SFL113-2in%';

select * from tb_rule where rule_id = 296244;