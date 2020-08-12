from django.db import models


class TbTools(models.Model):
    tool_name = models.CharField(max_length=10)
    tool_version = models.CharField(max_length=10)


class TbRegisters(models.Model):
    register_date = models.DateField()
    tool_id = models.ForeignKey(TbTools, on_delete=models.CASCADE)


class TbReports(models.Model):
    report_time = models.DateTimeField()
    report_duration = models.DurationField()
    report_ratio = models.FloatField()
    report_environment = models.CharField(max_length=30)
    register_id = models.ForeignKey(TbRegisters, on_delete=models.CASCADE)


class TbDocuments(models.Model):
    document_ext = models.CharField(max_length=5)
    document_name = models.CharField(max_length=25)
    document_file = models.CharField(max_length=250)
    document_os = models.IntegerField()
    document_status = models.CharField(max_length=15)
    document_reason = models.CharField(max_length=50)
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)


class TbErrors(models.Model):
    error_desc = models.CharField(max_length=250)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=100)
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)