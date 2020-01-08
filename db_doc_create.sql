
tb_rel_primary_suports_dcuse db_materials;

create table tb_doc_area(
	tb_doc_area_pk int auto_increment,
	tb_doc_area_os varchar(30) not null,
	tb_doc_area_descricao text,
	primary key (tb_doc_area_pk)
) engine = MyISAM;
create table tb_doc_subareas(
	tb_doc_subareas_pk int auto_increment,
	tb_doc_subareas_tb_area_fk int,
	tb_doc_subareas_desc varchar(50),
	primary key (tb_doc_subareas_pk), 
	foreign key (tb_doc_subareas_tb_area_fk) references tb_doc_area(tb_doc_area_pk)
) engine = MyISAM;
create table tb_doc_documentos(
	tb_doc_documentos_pk int auto_increment,
	tb_doc_documentos_tb_subareas_fk int,
	tb_doc_documentos_nome varchar(70),
	primary key (tb_doc_documentos_pk),
	foreign key (tb_doc_documentos_tb_subareas_fk) references tb_doc_subareas(tb_doc_subareas_pk)
) engine = MyISAM;
create table tb_doc_rev(
	tb_doc_rev_pk int auto_increment,
	tb_doc_rev_tb_doc_documentos_fk int,
	tb_doc_rev_rev int,
	tb_doc_rev_usuario text,
	tb_doc_rev_data datetime,
	tb_doc_rev_path longtext,
	primary key (tb_doc_rev_pk),
	foreign key (tb_doc_rev_tb_doc_documentos_fk) references tb_doc_documentos(tb_doc_documentos_pk)
) engine = MyISAM;

select * from tb_doc_area inner join (tb_doc_subareas inner join (tb_doc_documentos inner join tb_rev 
on tb_doc_documentos.tb_doc_documentos_pk = tb_doc_rev.tb_doc_rev_tb_documentos_fk) 
on tb_doc_subareas.tb_subareas_pk = tb_documentos.tb_documentos_tb_rev_fk) 
on tb_doc_area.tb_doc_area_pk = tb_doc_subareas.tb_doc_subareas_tb_area_fk;

select * from tb_doc_subareas;
select * from tb_doc_area where tb_doc_area_os like '5%';

use db_materials;
select tb_supdc_code from tb_suports_dc where tb_supdc_pt_desc is null or tb_supdc_pt_desc = 'nan' or tb_supdc_pt_desc = '-';
select tb_supdc_code from tb_suports_dc where tb_supdc_eng_desc is null or tb_supdc_eng_desc = 'nan' or tb_supdc_eng_desc = '-';
select tb_supdc_code from tb_suports_dc where tb_supdc_supplied is null;
select tb_psup_code from tb_primary_suports where tb_psup_weight = 0;

use db_intranet;
select tb_os_num_os,tb_os_descricao from tb_os where tb_os_exibir = 'sim' and tb_os_tipo = 'os';
select tb_cg_nome from tb_cadastro_geral where tb_cg_id = 2516;
select * from tb_areas;
select * from tb_os;
DROP TABLE `db_materials`.`tb_rel_primary_suports_dc`; 

use db_msys;
SELECT id_eap,eap_nome FROM eap LEFT JOIN proposta ON eap.id_proposta = proposta.id_proposta WHERE id_os = 2093;
SELECT eap_nome FROM eap LEFT JOIN proposta ON eap.id_proposta = proposta.id_proposta WHERE id_os like '2093%';