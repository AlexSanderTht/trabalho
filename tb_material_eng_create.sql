use db_materials;
create table tb_material_eng(
	tb_material_eng_pk bigint auto_increment not null,
	tb_material_eng_long_desc text,
	tb_material_eng_family varchar(50),
	tb_material_eng_dimension varchar(50),
	tb_material_eng_tb_material_fk bigint,
	tb_material_eng_tb_family_fk bigint,
	primary key (tb_material_eng_pk),
	unique (tb_material_eng_tb_material_fk),
	foreign key (tb_material_eng_tb_material_fk) references tb_material(material_id),
	foreign key (tb_material_eng_tb_family_fk) references tb_family(family_id)
)engine = MyISAM;

#Só para teste, não precisa criar o que tem embaixo.
select material_id, family_id from tb_material where material_code = "MGPGACGBC48";
select * from tb_material_eng;
insert into tb_material_eng (tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family,
                                                        tb_material_eng_tb_material_FK, tb_material_eng_tb_family_FK)
                           values ('FLAT BAR #5/16" (7.93mm) x 3" ASTM A36','#5/16" x 3"','FLAT BAR A36', '123648', '951');

select material_unit, tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family, material_weight 
from tb_material inner join tb_material_eng on  tb_material.material_id = tb_material_eng.tb_material_eng_tb_material_fk;