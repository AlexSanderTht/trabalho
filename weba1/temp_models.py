# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class TbQueueTaskCelery(models.Model):
    tb_que_tas_cel_id = models.AutoField(primary_key=True)
    tb_que_tas_cel_task_id = models.CharField(unique=True, max_length=255)
    tb_que_tas_cel_name = models.CharField(max_length=255)
    tb_que_tas_cel_id_user = models.IntegerField()
    tb_que_tas_cel_user_name = models.CharField(max_length=255, blank=True, null=True)
    tb_que_tas_cel_os_num = models.CharField(max_length=50, blank=True, null=True)
    tb_que_tas_cel_area = models.CharField(max_length=50, blank=True, null=True)
    tb_que_tas_cel_status = models.CharField(max_length=20)
    tb_que_tas_cel_worker_queue = models.CharField(max_length=50, blank=True, null=True)
    tb_que_tas_cel_created_at = models.DateTimeField()
    tb_que_tas_cel_started_at = models.DateTimeField(blank=True, null=True)
    tb_que_tasdb_a1flx_cel_finished_at = models.DateTimeField(blank=True, null=True)
    tb_que_tas_cel_result = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_queue_task_celery'
