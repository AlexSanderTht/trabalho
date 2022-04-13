from django.db import models


class TbAlocHistogramas(models.Model):
    tb_aloc_id = models.AutoField(primary_key=True)
    tb_aloc_desc = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_aloc_histogramas'


class TbCargoLevel(models.Model):
    tb_level_id = models.AutoField(primary_key=True)
    tb_level_desc = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_cargo_level'


class TbHistClassificacao(models.Model):
    tb_cl_id = models.AutoField(primary_key=True)
    tb_cl_desc = models.CharField(max_length=30)

    class Meta:
        managed = False
        db_table = 'tb_hist_classificacao'


class TbHistogramas(models.Model):
    tb_hist_id = models.AutoField(primary_key=True)
    tb_hist_id_rev = models.IntegerField()
    tb_hist_id_os = models.IntegerField()
    tb_hist_id_cg = models.IntegerField()
    tb_hist_id_cl = models.ForeignKey(TbHistClassificacao, models.DO_NOTHING, db_column='tb_hist_id_cl')
    tb_hist_id_level = models.ForeignKey(TbCargoLevel, models.DO_NOTHING, db_column='tb_hist_id_level')
    tb_hist_id_disc = models.IntegerField()
    tb_hist_id_tipo = models.ForeignKey('TbTipoCusto', models.DO_NOTHING, db_column='tb_hist_id_tipo')
    tb_hist_id_campo_1 = models.IntegerField()
    tb_hist_id_campo_2 = models.CharField(max_length=200, blank=True, null=True)
    tb_hist_obs = models.CharField(max_length=200, blank=True, null=True)
    tb_hist_data_ini = models.DateField(blank=True, null=True)
    tb_hist_data_fim = models.DateField(blank=True, null=True)
    tb_hist_id_aloc = models.ForeignKey(TbAlocHistogramas, models.DO_NOTHING, db_column='tb_hist_id_aloc')

    class Meta:
        managed = False
        db_table = 'tb_histogramas'


class TbTipoCusto(models.Model):
    tb_tipo_id = models.AutoField(primary_key=True)
    tb_tipo_desc = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_tipo_custo'