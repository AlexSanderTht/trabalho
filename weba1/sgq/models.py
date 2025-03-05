from django.db import models


class TbPerson(models.Model):
    tb_per_id = models.AutoField(primary_key=True)
    tb_per_id_cg = models.IntegerField(blank=True, null=True)
    tb_per_id_proth = models.IntegerField(blank=True, null=True)
    tb_per_status = models.IntegerField(blank=True, null=True)
    tb_per_id_ldap = models.CharField(max_length=50, blank=True, null=True)
    tb_per_name = models.CharField(max_length=100)
    tb_per_initials = models.CharField(max_length=10, blank=True, null=True)
    tb_per_gender = models.CharField(max_length=1, blank=True, null=True)
    tb_per_birthday = models.DateTimeField(blank=True, null=True)
    tb_per_cpf = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        app_label = 'sgq'  # Certifique-se de que o app está correto
        managed = False
        db_table = 'tb_person'  # Nome da tabela no banco de dados

    def __str__(self):
        return f"id_per: {self.tb_per_id}, nome: {self.tb_per_name}\n"


class TbAcoesCorretivas(models.Model):
    tb_ac_co_id = models.AutoField(primary_key=True)
    tb_ac_co_id_rnc = models.ForeignKey('TbRnc', models.DO_NOTHING, db_column='tb_ac_co_id_rnc')
    tb_ac_co_acao = models.TextField()
    tb_ac_co_responsavel_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                    db_column='tb_ac_co_responsavel_id_per')
    tb_ac_co_prazo = models.DateTimeField()
    tb_ac_co_evidencia_path = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_acoes_corretivas'


class TbAcoesImediatas(models.Model):
    tb_ac_im_id = models.AutoField(primary_key=True)
    tb_ac_im_id_rnc = models.ForeignKey('TbRnc', models.DO_NOTHING, db_column='tb_ac_im_id_rnc')
    tb_ac_im_acao = models.TextField()
    tb_ac_im_responsavel_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                    db_column='tb_ac_im_responsavel_id_per')
    tb_ac_im_prazo = models.DateTimeField()
    tb_ac_im_evidencia_path = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_acoes_imediatas'


class TbAnaliseCausa(models.Model):
    tb_an_ca_id = models.AutoField(primary_key=True)
    tb_an_ca_id_rnc = models.ForeignKey('TbRnc', models.DO_NOTHING, db_column='tb_an_ca_id_rnc')
    tb_an_ca_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_an_ca_id_per')
    tb_an_ca_pergunta = models.TextField()
    tb_an_ca_resposta = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_analise_causa'


class TbArea(models.Model):
    tb_area_id = models.AutoField(primary_key=True)
    tb_area_id_un_neg = models.ForeignKey('TbUnidadeNegocio', models.DO_NOTHING, db_column='tb_area_id_un_neg')
    tb_area_cod = models.CharField(max_length=20)
    tb_area_cod_nome = models.CharField(unique=True, max_length=100)

    class Meta:
        managed = False
        db_table = 'tb_area'


class TbCaracterizacaoProblema(models.Model):
    tb_car_pro_id = models.AutoField(primary_key=True)
    tb_car_pro_id_rnc = models.OneToOneField('TbRnc', models.DO_NOTHING, db_column='tb_car_pro_id_rnc', blank=True,
                                             null=True)
    tb_car_pro_id_ori = models.ForeignKey('TbOrigem', models.DO_NOTHING, db_column='tb_car_pro_id_ori')
    tb_car_pro_solicitante_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                      db_column='tb_car_pro_solicitante_id_per',
                                                      related_name='tb_id_per_solicitante')
    tb_car_pro_responsavel_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                      db_column='tb_car_pro_responsavel_id_per',
                                                      related_name='tb_id_per_resposavel')
    tb_car_pro_id_sub_ar = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_car_pro_id_sub_ar')

    class Meta:
        managed = False
        db_table = 'tb_caracterizacao_problema'


class TbDescRnc(models.Model):
    tb_desc_rnc_id = models.AutoField(primary_key=True)
    tb_desc_rnc_id_rnc = models.ForeignKey('TbRnc', models.DO_NOTHING, db_column='tb_desc_rnc_id_rnc', blank=True,
                                           null=True)
    tb_desc_rnc_id_req = models.ForeignKey('TbRequisitos', models.DO_NOTHING, db_column='tb_desc_rnc_id_req')
    tb_desc_rnc_id_evid = models.ForeignKey('TbEvidencias', models.DO_NOTHING, db_column='tb_desc_rnc_id_evid')
    tb_desc_rnc_fato = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_desc_rnc'
        unique_together = (('tb_desc_rnc_id_rnc', 'tb_desc_rnc_id_req', 'tb_desc_rnc_id_evid'),)


class TbSolicitacao(models.Model):
    tb_sol_id = models.AutoField(primary_key=True)
    tb_sol_status = models.CharField(max_length=7, default='ABERTO')
    tb_sol_solicitante_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                      db_column='tb_sol_solicitante_id_per',
                                                      related_name='tb_sol_solicitante_id_per')
    tb_sol_responsavel_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                      db_column='tb_sol_responsavel_id_per',
                                                      related_name='tb_sol_responsavel_id_per')
    tb_sol_fato = models.TextField()
    tb_sol_id_req = models.ForeignKey('TbRequisitos', models.DO_NOTHING, db_column='tb_sol_id_req')

    class Meta:
        managed = False
        db_table = 'tb_solicitacao'


class TbRequisitos(models.Model):
    tb_req_id = models.AutoField(primary_key=True)
    tb_req_nome = models.CharField(unique=True, max_length=200, blank=True, null=True)
    tb_req_outros = models.TextField(blank=True, null=True)  # Campo para armazenar "Outros"

    class Meta:
        managed = False
        db_table = 'tb_requisitos'


class TbEvidencias(models.Model):
    tb_evid_id = models.AutoField(primary_key=True)
    tb_evid_id_rnc_id = models.ForeignKey('TbRnc', models.DO_NOTHING, db_column='tb_evid_id_rnc_id', blank=False,
                                          null=False)
    tb_evid_text = models.TextField(blank=True, null=True)
    tb_evid_arq = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_evidencias'


class TbOrigem(models.Model):
    tb_ori_id = models.AutoField(primary_key=True)
    tb_ori_nome = models.CharField(unique=True, max_length=200)

    class Meta:
        managed = False
        db_table = 'tb_origem'


class TbRnc(models.Model):
    tb_rnc_id = models.AutoField(primary_key=True)
    tb_rnc_id_rnc_orig = models.IntegerField(blank=True, null=True)
    tb_rnc_num = models.IntegerField()
    tb_rnc_num_ano = models.IntegerField()
    tb_rnc_data_criacao = models.DateField(auto_now_add=True)
    tb_rnc_status = models.CharField(max_length=7)
    tb_rnc_data_encerramento = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_rnc'
        unique_together = (('tb_rnc_num', 'tb_rnc_num_ano'),)

    def __str__(self):
        return f'{self.tb_rnc_num}/{self.tb_rnc_num_ano}'


class TbRncOuvintes(models.Model):
    tb_rnc_ouv_id = models.AutoField(primary_key=True)
    tb_rnc_ouv_id_rnc = models.OneToOneField(TbRnc, models.DO_NOTHING, db_column='tb_rnc_ouv_id_rnc')
    tb_rnc_ouv_id_rnc_per = models.IntegerField(unique=True)

    class Meta:
        managed = False
        db_table = 'tb_rnc_ouvintes'


class TbSubArea(models.Model):
    tb_sub_ar_id = models.AutoField(primary_key=True)
    tb_sub_ar_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_sub_ar_id_area')
    tb_sub_ar_nome = models.CharField(unique=True, max_length=100)

    class Meta:
        managed = False
        db_table = 'tb_sub_area'


class TbUnidadeNegocio(models.Model):
    SIM_NAO_CHOICES = [
        ('sim', 'Sim'),
        ('nao', 'Não'),
    ]

    tb_uni_neg_id = models.AutoField(primary_key=True)
    tb_uni_neg_cod = models.CharField(unique=True, max_length=50)
    tb_uni_neg_exibir = models.CharField(max_length=3, choices=SIM_NAO_CHOICES, default='sim', blank=False)

    class Meta:
        managed = False
        db_table = 'tb_unidade_negocio'


class TbCausaRaiz(models.Model):
    tb_cau_ra_iden_id = models.AutoField(primary_key=True)
    tb_cau_ra_iden_id_rnc_id = models.ForeignKey(TbRnc, models.DO_NOTHING, db_column='tb_cau_ra_iden_id_rnc_id',
                                                 blank=False, null=False)
    tb_cau_ra_iden_text = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_causa_raiz'


class TbBo(models.Model):
    tb_bo_id = models.AutoField(primary_key=True)
    tb_bo_num = models.IntegerField()
    tb_bo_num_ano = models.IntegerField(unique=True)
    tb_bo_data_criacao = models.DateTimeField()
    tb_bo_osof = models.CharField(max_length=2)

    class Meta:
        managed = False
        db_table = 'tb_bo'

    def __str__(self):
        return f'BO {self.tb_bo_num_ano}'


class TbBoAcaoCorretiva(models.Model):
    tb_co_ac_co_id = models.AutoField(primary_key=True)
    tb_bo_ac_co_id_bo = models.ForeignKey(TbBo, models.DO_NOTHING, db_column='tb_bo_ac_co_id_bo')
    tb_bo_ac_co_acao = models.TextField()
    tb_bo_ac_co_prazo = models.DateTimeField()
    tb_bo_ac_co_evidencia = models.TextField(blank=True, null=True)
    tb_bo_ac_co_evidencia_arq = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_bo_acao_corretiva'


class TbBoCaracteristica(models.Model):
    tb_bo_car_id = models.AutoField(primary_key=True)
    tb_bo_car_id_bo = models.ForeignKey(TbBo, models.DO_NOTHING, db_column='tb_bo_car_id_bo')
    tb_bo_car_ori_id = models.IntegerField()  # Provavelmente deveria ser uma ForeignKey para TbOrigem
    tb_bo_car_solicitante_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                     db_column='tb_bo_car_solicitante_id_per',
                                                     related_name='tb_bo_id_per_solicitante')
    tb_bo_car_responsavel_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING,
                                                     db_column='tb_bo_car_responsavel_id_per',
                                                     related_name='tb_bo_id_per_responsavel')
    tb_bo_car_id_sub_ar = models.IntegerField()  # Provavelmente deveria ser uma ForeignKey para TbSubArea
    tb_bo_car_fato = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_bo_caracteristica'


def consoleLog():
    tb_area_id_neg = TbArea.tb_area_id_un_neg.objects.alL()
    print(tb_area_id_neg)


if __name__ == "__main__":
    consoleLog()
