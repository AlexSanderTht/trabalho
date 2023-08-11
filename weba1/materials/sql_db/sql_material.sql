USE db_materials;

CREATE TABLE IF NOT EXISTS tb_material_revision (
    material_revision_id bigint(20) NOT NULL AUTO_INCREMENT,
    material_revision_id_material INT NOT NULL,
    material_revision_code char(20) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_long_desc text CHARACTER SET latin1 COLLATE latin1_general_cs,
    material_revision_short_desc char(150) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_unit char(25) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_unit_buy char(25) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_dimension char(50) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_weight double DEFAULT NULL,
    material_revision_manufacturer char(50) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_supplier char(50) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_family_id bigint(20) DEFAULT NULL,
    material_revision_extra_1 char(100) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_extra_2 char(100) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_extra_3 char(100) CHARACTER SET latin1 COLLATE latin1_general_cs DEFAULT NULL,
    material_revision_log_user varchar(50) COLLATE latin1_general_ci DEFAULT NULL,
    material_revision_log_date datetime DEFAULT NULL,
    material_revision_rev int(11) DEFAULT NULL,
    PRIMARY KEY (material_revision_id)
);


