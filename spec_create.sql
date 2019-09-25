CREATE DATABASE db_spec;
use db_spec;
create table spec_material(
	id_material_PK varchar(11) not null,
	desc_material tinytext,
    primary key (id_material_PK)
);
create table spec_norm_group(
	id_norm_group_PK varchar(11) not null,
    desc_norm_group tinytext,
    id_material_FK varchar(11) not null,
    primary key (id_norm_group_PK),
    foreign key (id_material_FK) references spec_material(id_material_PK)
);
create table spec_norm(
	id_norm_PK varchar(25) not null,
    desc_norm tinytext,
    year_norm year,
    id_norm_group_FK varchar(11) not null,
    primary key (id_norm_PK),
    foreign key (id_norm_group_FK) references spec_norm_group(id_norm_group_PK)
);
create table spec_attrib_group(
	id_attrib_group_PK smallint(255) unsigned auto_increment not null,
    desc_attrib_group tinytext,
    id_norm_FK varchar(25) not null,
    primary key (id_attrib_group_PK),
    foreign key (id_norm_FK) references spec_norm(id_norm_PK)
);
create table spec_attrib(
	id_attrib_PK mediumint(255) unsigned auto_increment not null,
    desc_attrib tinytext,
    value_attrib tinytext,
    id_attrib_group_FK smallint(255) unsigned not null,
    primary key (id_attrib_PK),
    foreign key (id_attrib_group_FK) references spec_attrib_group(id_attrib_group_PK)
);
select * from spec_material;
select * from spec_norm_group;
select * from spec_norm;
select * from spec_attrib_group;
select * from spec_attrib;
select * from spec_material inner join (spec_norm_group inner join (spec_norm inner join (spec_attrib_group inner join spec_attrib 
on spec_attrib_group.id_attrib_group_PK = spec_attrib.id_attrib_group_FK) 
on spec_norm.id_norm_PK = spec_attrib_group.id_norm_FK) 
on spec_norm_group.id_norm_group_PK = spec_norm.id_norm_group_FK) 
on spec_material.id_material_PK = spec_norm_group.id_material_FK;
select desc_attrib, value_attrib from spec_attrib_group inner join spec_attrib on spec_attrib_group.id_attrib_group_PK = spec_attrib.id_attrib_group_FK 
where spec_attrib_group.id_norm_FK = 'ASME B35 2016';
alter table spec_norm drop column year_norm;
alter table spec_attrib_group drop column desc_attrib_group;
select last_insert_id();
show tables;