# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class TbArea(models.Model):
    area_id = models.BigAutoField(primary_key=True)
    project_id = models.BigIntegerField(blank=True, null=True)
    area_code = models.CharField(max_length=10, db_collation='latin1_general_cs', blank=True, null=True)
    area_name = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    area_mfactor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_area'


class TbCatalog(models.Model):
    catalog_id = models.BigAutoField(primary_key=True)
    catalog_order = models.BigIntegerField(blank=True, null=True)
    catalog_name = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_catalog'


class TbConfig(models.Model):
    config_id = models.BigAutoField(primary_key=True)
    config_param = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    config_value = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_config'


class TbFamily(models.Model):
    family_id = models.BigAutoField(primary_key=True)
    family_order = models.BigIntegerField(blank=True, null=True)
    family_name = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_family'


class TbGroup(models.Model):
    group_id = models.BigAutoField(primary_key=True)
    catalog_id = models.BigIntegerField(blank=True, null=True)
    group_code = models.CharField(unique=True, max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    group_name = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_group'


class TbGroupItem(models.Model):
    item_id = models.BigAutoField(primary_key=True)
    group_id = models.BigIntegerField(blank=True, null=True)
    material_id = models.BigIntegerField(blank=True, null=True)
    item_qty = models.FloatField(blank=True, null=True)
    item_dim_1 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    item_dim_2 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    item_dim_3 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    item_class = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_group_item'


class TbGroupSub(models.Model):
    sub_id = models.BigAutoField(primary_key=True)
    sub_owner = models.BigIntegerField(blank=True, null=True)
    group_id = models.BigIntegerField(blank=True, null=True)
    sub_qty = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_group_sub'


class TbInk(models.Model):
    ink_id = models.BigAutoField(primary_key=True)
    material_id = models.BigIntegerField()
    volume_solid = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_ink'


class TbList(models.Model):
    list_id = models.BigAutoField(primary_key=True)
    project_id = models.BigIntegerField(blank=True, null=True)
    list_code = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)
    list_name = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_list'


class TbListArea(models.Model):
    list_area_id = models.BigAutoField(primary_key=True)
    list_id = models.BigIntegerField(blank=True, null=True)
    area_id = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_list_area'


class TbListRevision(models.Model):
    revision_id = models.BigAutoField(primary_key=True)
    list_id = models.BigIntegerField(blank=True, null=True)
    revision_number = models.CharField(max_length=3, db_collation='latin1_general_cs', blank=True, null=True)
    revision_desc = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)
    revision_owner = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    revision_date = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_list_revision'


class TbMaterial(models.Model):
    material_id = models.BigAutoField(primary_key=True)
    material_code = models.CharField(max_length=20, db_collation='latin1_general_cs', blank=True, null=True)
    material_long_desc = models.TextField(db_collation='latin1_general_cs', blank=True, null=True)
    material_short_desc = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)
    material_unit = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_unit_buy = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_dimension = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    material_weight = models.FloatField(blank=True, null=True)
    material_manufacturer = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    material_supplier = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    family_id = models.BigIntegerField(blank=True, null=True)
    material_extra_1 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    material_extra_2 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    material_extra_3 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_material'


class TbMaterialEng(models.Model):
    tb_material_eng_pk = models.BigAutoField(primary_key=True)
    tb_material_eng_long_desc = models.TextField(blank=True, null=True)
    tb_material_eng_family = models.CharField(max_length=50, blank=True, null=True)
    tb_material_eng_dimension = models.CharField(max_length=50, blank=True, null=True)
    tb_material_eng_tb_material_fk = models.BigIntegerField(unique=True, blank=True, null=True)
    tb_material_eng_tb_family_fk = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_material_eng'


class TbMaterialRevision(models.Model):
    material_revision_id = models.BigAutoField(primary_key=True)
    material_revision_id_material = models.IntegerField()
    material_revision_code = models.CharField(max_length=20, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_long_desc = models.TextField(db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_short_desc = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_unit = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_unit_buy = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_dimension = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_weight = models.FloatField(blank=True, null=True)
    material_revision_manufacturer = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_supplier = models.CharField(max_length=50, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_family_id = models.BigIntegerField(blank=True, null=True)
    material_revision_extra_1 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_extra_2 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_extra_3 = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    material_revision_log_user = models.CharField(max_length=50, db_collation='latin1_general_ci', blank=True, null=True)
    material_revision_log_date = models.DateTimeField(blank=True, null=True)
    material_revision_rev = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_material_revision'


class TbPrimarySuports(models.Model):
    tb_psup_pk = models.BigAutoField(primary_key=True)
    tb_psup_code = models.CharField(unique=True, max_length=50)
    tb_psup_pt_desc = models.TextField(blank=True, null=True)
    tb_psup_eng_desc = models.TextField(blank=True, null=True)
    tb_psup_h = models.BigIntegerField(blank=True, null=True)
    tb_psup_l = models.BigIntegerField(blank=True, null=True)
    tb_psup_weight = models.FloatField(blank=True, null=True)
    tb_psup_dimension = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_primary_suports'


class TbPrivilege(models.Model):
    privilege_id = models.BigAutoField(primary_key=True)
    privilege_order = models.BigIntegerField(blank=True, null=True)
    privilege_name = models.CharField(max_length=20, db_collation='latin1_general_cs', blank=True, null=True)
    privilege_info = models.CharField(max_length=255, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_privilege'


class TbProduct(models.Model):
    product_id = models.BigAutoField(primary_key=True)
    area_id = models.BigIntegerField(blank=True, null=True)
    product_code = models.CharField(max_length=150, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_product'


class TbProductGroup(models.Model):
    prod_gro_id = models.BigAutoField(primary_key=True)
    product_id = models.BigIntegerField(blank=True, null=True)
    group_id = models.BigIntegerField(blank=True, null=True)
    group_qty = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_product_group'


class TbProductMaterial(models.Model):
    prod_mat_id = models.BigAutoField(primary_key=True)
    product_id = models.BigIntegerField(blank=True, null=True)
    material_id = models.BigIntegerField(blank=True, null=True)
    material_qty = models.FloatField(blank=True, null=True)
    material_dim_1 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_dim_2 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    material_dim_3 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_product_material'


class TbProject(models.Model):
    project_id = models.BigAutoField(primary_key=True)
    project_code = models.CharField(max_length=10, db_collation='latin1_general_cs', blank=True, null=True)
    project_name = models.CharField(max_length=250, db_collation='latin1_general_cs', blank=True, null=True)
    project_client = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_project'


class TbRelPrimarySuportsDc(models.Model):
    tb_rel_psup_supdc_pk = models.BigAutoField(primary_key=True)
    tb_rel_psup_supdc_code = models.CharField(unique=True, max_length=50, blank=True, null=True)
    tb_rel_psup_supdc_psup_fk = models.BigIntegerField(blank=True, null=True)
    tb_rel_psup_supdc_supdc_fk = models.BigIntegerField(blank=True, null=True)
    tb_rel_psup_supdc_size = models.PositiveIntegerField(blank=True, null=True)
    tb_rel_psup_supdc_quantity = models.PositiveIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_rel_primary_suports_dc'


class TbRevisionItem(models.Model):
    item_id = models.BigAutoField(primary_key=True)
    revision_id = models.BigIntegerField(blank=True, null=True)
    area_id = models.BigIntegerField(blank=True, null=True)
    product_id = models.BigIntegerField(blank=True, null=True)
    mat_gro_type = models.CharField(max_length=1, db_collation='latin1_general_cs', blank=True, null=True)
    mat_gro_id = models.BigIntegerField(blank=True, null=True)
    mat_gro_qty = models.FloatField(blank=True, null=True)
    mat_gro_dim_1 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    mat_gro_dim_2 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)
    mat_gro_dim_3 = models.CharField(max_length=25, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_revision_item'


class TbRule(models.Model):
    rule_id = models.BigAutoField(primary_key=True)
    rule_owner = models.BigIntegerField(blank=True, null=True)
    rule_code = models.CharField(max_length=5, db_collation='latin1_general_cs', blank=True, null=True)
    rule_name = models.CharField(max_length=255, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_rule'


class TbRuleItem(models.Model):
    item_id = models.BigAutoField(primary_key=True)
    rule_id = models.BigIntegerField(blank=True, null=True)
    item_order = models.IntegerField(blank=True, null=True)
    item_code = models.CharField(max_length=5, db_collation='latin1_general_cs', blank=True, null=True)
    item_name = models.CharField(max_length=255, db_collation='latin1_general_cs', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_rule_item'


class TbSuportsDc(models.Model):
    tb_supdc_pk = models.BigAutoField(primary_key=True)
    tb_supdc_code = models.CharField(unique=True, max_length=50)
    tb_supdc_weight = models.FloatField(blank=True, null=True)
    tb_supdc_supplied = models.CharField(max_length=10, blank=True, null=True)
    tb_supdc_pt_desc = models.TextField(blank=True, null=True)
    tb_supdc_eng_desc = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_suports_dc'


class TbUser(models.Model):
    user_id = models.BigAutoField(primary_key=True)
    user_code = models.CharField(max_length=10, db_collation='latin1_general_cs', blank=True, null=True)
    user_name = models.CharField(max_length=100, db_collation='latin1_general_cs', blank=True, null=True)
    user_pass = models.CharField(max_length=20, db_collation='latin1_general_cs', blank=True, null=True)
    privilege_id = models.BigIntegerField(blank=True, null=True)
    user_active = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_user'


class TbUserCatalog(models.Model):
    user_catalog_id = models.BigAutoField(primary_key=True)
    user_id = models.BigIntegerField(blank=True, null=True)
    catalog_id = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_user_catalog'


class TbUserProject(models.Model):
    user_project_id = models.BigAutoField(primary_key=True)
    user_id = models.BigIntegerField(blank=True, null=True)
    project_id = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_user_project'
