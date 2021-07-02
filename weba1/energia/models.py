from django.db import models


class TbTurbinas(models.Model):
    tb_turb_id = models.AutoField(primary_key=True)
    tb_turb_name = models.CharField(max_length=100)

    tb_turb_serial = models.CharField(max_length=100)

    objects: models.Manager()
    class Meta:
        app_label = 'energia'
        managed = False
        db_table = 'tb_area'  # Nome da tabela no banco de dados, alterar conforme o que for criado em devel
        unique_together = (('tb_turb_name', 'tb_turb_serial'),)


class TbGeradorLog(models.Model):
    tb_ge_log_id = models.AutoField(primary_key=True)  # Chave estrangeira da tabela
    tb_ge_log_reason = models.CharField(max_length=100, null=False)  # Razão do log
    tb_ge_log_data = models.DateField(null=False)
    tb_ge_log_time = models.TimeField(null=False)
    tb_ge_log_pkw = models.CharField(max_length=100, null=False)
    tb_ge_log_pkw = models.DecimalField(null=True)

    objects: models.Manager()
    class Meta:
        app_label = 'energia'
        managed = False
        db_table = 'tb_rel_ali_carga'  # Nome da tabela no banco de dados, alterar conforme o que for criado em devel
        unique_together = (('tb_ge_log_reason', 'tb_ge_log_data', 'tb_ge_log_time'),)
