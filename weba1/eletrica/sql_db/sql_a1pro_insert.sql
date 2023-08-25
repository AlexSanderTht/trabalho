insert into tb_tipo_cabo_funcao(tb_tc_f_nome, tb_tc_f_sigla) values
('ALIMENTAÇÃO MOTORES', 'ALIMT'),
('ALIMENTAÇÃO DE TRANSFORMADORES', 'ALITR'),
('ALIMENTAÇÃO SIST. AUXILIARES', 'ALISA'),
('CONTROLE DE PAINÉIS E TRAFOS', 'CTPNT'),
('COMANDO', 'CMNDO'),
('COMUNICAÇÃO', 'CMNCO'),
('ATERRAMENTO', 'ATRMT'),
('TERMOPAR', 'TRMOP'),
('TERMOPAR - 4 PARES', 'TRMP4'),
('TERMORESISTENCIA', 'TRMRT'),
('ALIMENTAÇÃO DE COMANDO', 'ALICM'),
('CONTROLE', 'CTRLE'),
('ENCODER', 'ENCDR'),
('RESISTÊNCIAS AQUEC. MOTORES', 'RSAQM'),
('ALIMENTAÇÃO DE PAINÉIS', 'ALIPN'),
('TERMISTORES', 'TRMST'),
('ALIMENTAÇÃO FREIO DE MOTORES', 'ALIFM'),
('ALIMENTAÇÃO DE EXCITAÇÃO', 'ALIEX'),
('MÉDIA TENSÃO', 'MDTSO');

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ALI_660',NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ALI_138',NULL,'ALIMENTACAO', 13800, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA_ALM.COM',NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIG_TRIP',NULL,'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIG_SENS',NULL, 'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA_660',NULL ,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA_125',NULL,'ALIMENTACAO', 125, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA_ALM.ILU',NULL, 'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA_ALIM.RES',NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ALI_416',NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIG_BOT',NULL,'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MO_4160',NULL, 'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ACS_RES',NULL,'ACESSORIO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ACS_ENC',NULL,'ACESSORIO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MO_660',NULL, 'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('ACS_PT100',NULL, 'ACESSORIO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('BA_660',NULL, 'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIG_SUP',NULL, 'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT_125', NULL,'ALIMENTACAO', 125, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT-AUX-220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FT-COM-220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT-AUX-220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('CA-FNT-COM-220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MO_ACESS', NULL,'ACESSORIO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MO_ACESS_127', NULL,'ACESSORIO', 127, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MO_ACESS_220', NULL,'ACESSORIO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MOT-FT_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MOT-FT_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MOT-FT_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MOT-FT_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('MOT-FT_4160', NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-F_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-F_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-F_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-F_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-F_4160', NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FT_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FT_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FT_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FT_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FT_4160', NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FNT_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FNT_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FNT_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FNT_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('PN-FNT_4160', NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('QSA-F_660P', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('QSA-F_660R', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('UPS-FNT_220F', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('UPS-FNT_220R', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('UPS-FNT_380F', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('UPS-FNT_380R', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIN-CCM-1', NULL,'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIN-RES-1', NULL,'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('SIN-RES-2', NULL,'SINAL', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));

insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_220', NULL,'ALIMENTACAO', 220, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_380', NULL,'ALIMENTACAO', 380, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_440', NULL,'ALIMENTACAO', 440, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_660', NULL,'ALIMENTACAO', 660, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_4160', NULL,'ALIMENTACAO', 4160, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_13800', NULL,'ALIMENTACAO', 13800, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));
insert into tb_funcao_geral(tb_fg_nome, tb_fg_desc, tb_fg_tipo, tb_fg_tensao, tb_fg_id_tc) value ('TR-F_34500', NULL,'ALIMENTACAO', 34500, (SELECT tb_tc_f_id FROM tb_tipo_cabo_funcao WHERE tb_tc_f_nome = 'ALIMENTAÇÃO MOTORES'));


insert into tb_status(tb_stt_nome, tb_stt_desc) value('AB', 'PARA COTAÇÃO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('CC', 'COM COMENTÁRIOS');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('CO', 'PARA COMPRA');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('CS', 'CERTIFICADO A SER COMPLETADO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('CL', 'CANCELADO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('CT', 'CERTIFICADO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('LE', 'PARA EXECUÇÃO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('PA', 'PARA APROVAÇÃO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('PI', 'PARA INFORMAÇÃO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('PR', 'PRELIMINAR');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('SO', 'PARA COTAÇÃO');
insert into tb_status(tb_stt_nome, tb_stt_desc) value('PC', 'PARA COMENTÁRIOS');

INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOCAD', 'Não há equipamentos cadastrado no banco', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('IDDIF', 'Equipamento está no banco porém tem um ID diferente dá planilha', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('DIFDBPLAN', 'Há uma diferença entre o tipo do equipamento no banco e o que está na planilha', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('CHANGE', 'Dados são válidos e mudaram, precisa de atualização', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOCHANGE', 'Dados são válidos mas não mudaram desde a ultima atualização', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOLINK', 'Não há ligação feita pois não há um equipamento cadastrado', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('LINK', 'Há uma conexão feita, é necessário atualizar os dados da conexão', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOLINKINDB', 'Essa ligação não está cadastrada no banco', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOFUNC', 'Não há uma função cadastrada, é necessário haver uma antes do cadastramento dos equipamentos e ligações', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('LOADPROBLEM', 'O tipo de carga não é compatível com o aceitado pelo programa', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('TYPECONNECTION', 'O tipo de conexão é errado as possíveis são -> ("PRIM", "COM", "AUX")', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('SINALPROBLEM', 'O tipo de função é Sinal porém o campo com o nome do Sinal está vazio', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('ACESSORIOPROBLEM', 'O tipo de função é Acessório porém o campo com o nome do Acessório está vazio', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('GAVMODIFY', 'Houve uma modificação no cubículo e na gaveta necessário reinserir', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('GAVNAMEPROBLEM', 'Cubiculo e gaveta estão escritos de forma errada', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('ISGAV', 'Há dado da gaveta na planiha mas não no banco ', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('IDEQUIPPROBLEM', 'O id informado na planilha não é de nenhum equipamento', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('CHANGETAG', 'Tag mudou nessa versão da planilha', 'WARNING');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('NOTAG', 'TAG ou o tipo do equipamento não existe, verifique essas informações nos equipamentos', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('DUPLICATED', 'Combinação entre Tag do equipamento, Tag do alimentador e a função de conexão está repetida', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('INVALIDVALUE', 'Colunas de valores com problema, esperava-se um número mas tinha uma string verificar -> column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao, column_fator_potencia, column_rendimento, column_rpm, column_n_polos, column_ver', 'ERROR');
INSERT INTO tb_problem_status_pro (tb_psttp_cod, tb_psttp_desc, tb_psttp_status) value('TIPOALIMINVALI', 'O tipo de alimentação não está cadastrado no banco', 'ERROR');

INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOL', 'DIRETA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOLR', 'DIRETA C/ REVERSÃO','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('VFD',	'INV. FREQUÊNCIA','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('ALM','ALIMENTADOR','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('VSD','INV. FREQUÊNCIA','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('SS','SOFT STARTER','SOFT STARTER');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('REV','DIRETA C/ REVERSÃO','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('MMD','MULTI MOTOR DRIVE','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('HS','PARTIDA PESADA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('CB','ALIMENTADOR','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('VFD AUMA','INV. FREQUÊNCIA AUMA','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('REV AUMA','DIRETA REVERSÃO AUMA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('REV AUMA 4-20','DIRETA REVERSÃO AUMA 4-20','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOL SAFETY','DIRETA COM SEGURANÇA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('SSR','SOFT STARTER','SOFT STARTER');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('SEW CFREIO','INV. FREQUÊNCIA SEW','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOLR SAFETY','DIRETA C/ REVERSÃO SEGURA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('VFD SAFE','INV. FREQUÊNCIA C/ SEGURANÇA','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOLR_FR','DIRETA REVERSÍVEL C/ FREIO','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOL2R','DIRETA REVERSÍVEL 2 VELOCIDADE','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOL2V','DIRETA 2 VELOCIDADES','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('VFDR','INVERSOR C/ REVERSÃO','INVERSOR');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('DOLR AUMA','DIRETA REVERSÃO AUMA','DIRETA');
INSERT INTO tb_tipo_partida (tb_tp_nome, tb_tp_desc, tb_tp_tipo) values('ALM_VFD',	'ALIM. COM CABO CONCENTRICO','INVERSOR');



INSERT INTO tb_formacao(tb_form_tipo, tb_form_desc) VALUES
('MULTICONDUTORES', '1 x 2'),
('MULTICONDUTORES', '1 x 3'),
('MULTICONDUTORES', '1 x 1'),
('MULTICONDUTORES', '1 x 4'),
('MULTICONDUTORES', '1 x 9'),
('MULTICONDUTORES', '1 x 5'),
('MULTICONDUTORES', '1 x 7'),
('MULTICONDUTORES', '1 x 10'),
('MULTICONDUTORES', '1 x 12'),
('MULTICONDUTORES', '1 x 13'),
('MULTICONDUTORES', '1 x 8'),
('MULTICONDUTORES', '1 x 19'),
('MULTICONDUTORES', '1 x 14'),
('MULTICONDUTORES', '1 x 25'),
('MULTICONDUTORES', '1 x 20'),
('MULTICONDUTORES', '1 x 2 + sh'),
('MULTICONDUTORES', '1 x 4 + sh'),
('MULTICONDUTORES', '1 x 6 + sh'),
('MULTICONDUTORES', '1 x 8 + sh'),
('MULTICONDUTORES', '1 x 3 + sh'),
('MULTICONDUTORES', '1 x 9 + sh'),
('MULTICONDUTORES', '1 x 12 + sh'),
('MULTICONDUTORES', '1 x 5 + sh'),
('MULTIPARES', '1P + sh'),
('MULTIPARES', '2P + sh'),
('MULTIPARES', '4P + sh'),
('MULTIPARES', '3P + sh'),
('MULTIPARES', '5P + sh'),
('MULTIPARES', '6P + sh'),
('MULTIPARES', '7P + sh'),
('MULTIPARES', '8P + sh'),
('MULTIPARES', '9P + sh'),
('MULTITERNAS', '8T + sh'),
('MULTITERNAS', '1T + sh'),
('MULTITERNAS', '2T + sh'),
('MULTITERNAS', '3T + sh'),
('MULTITERNAS', '4T + sh'),
('MULTITERNAS', '5T + sh'),
('MULTITERNAS', '6T + sh'),
('MULTITERNAS', '7T + sh'),
('MULTITERNAS', '9T + sh');

INSERT INTO tb_secao(tb_sec_desc) VALUE ('0,5'),
('1,0'),
('1,5'),
('2,5'),
('4'),
('6'),
('10'),
('16'),
('25'),
('35'),
('50'),
('70'),
('95'),
('120'),
('150'),
('185'),
('240'),
('2x70'),
('2x95'),
('2x120'),
('2x150'),
('2x185'),
('2x240'),
('3x70'),
('3x95'),
('3x120'),
('3x150'),
('3x185'),
('3x240'),
('4x95'),
('4x120');

#INSERT INTO tb_setup_sinais(tb_setup_sin_id_sinais_os,tb_setup_sin_form_id,tb_setup_sin_sec_id, tb_setup_sin_ci_iso_id) VALUE (4,28,2,305);
#INSERT INTO tb_setup_acessorios(tb_setup_acess_id_acess_os, tb_setup_acess_id_form, tb_setup_acess_id_sec, tb_setup_acess_id_isol, tb_setup_acess_ci_id_iso) VALUE (20,2,3,1,1);

INSERT INTO tb_level_hierarchy(tb_lh_type_user, tb_lh_func_hierarchy) VALUES
('GERENTE DE DISCIPLINA', 'GERENTE DE EIA'),
('LÍDER DA OS', 'ENGENHEIRO/PROJETISTA RESPONSÁVEL PELA OS'),
('USUÁRIO DA DISCIPLINA', 'DESENHISTA PARA ELABORAÇÃO DOS DOCUMENTOS'),
('USUÁRIO DA EMPRESA', 'COMERCIAL/DIRETORES/FUNCIONÁRIOS DE OUTROS SETORES/ETC');



INSERT INTO tb_isol(tb_isol_material) VALUES
('PVC/PVC'),
('EPR/PVC'),
('SIL/SIL'),
('HEPR/PVC');

INSERT INTO tb_list_classe_isol(tb_list_ci_desc) VALUES
('0.6/1 KV'),
('0.75 KV'),
('0.3 KV'),
('3.6/6 KV'),
('6/10 KV'),
('8.7/15 KV'),
('12/20 KV'),
('15/25 KV'),
('20/35 KV'),
('27/46 KV');

INSERT INTO tb_classe_isol(tb_ci_type, tb_ci_id_list) VALUES
('BT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '0.6/1 KV')),
('BT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '750 V')),
('BT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '300 V')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '3.6/6 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '6/10 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '8.7/15 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '12/20 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '15/25 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '20/35 KV')),
('MT', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '27/46 KV')),
('NEUTRO', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '0.6/1 KV')),
('NEUTRO', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '750 V')),
('NEUTRO', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '300 V')),
('TERRA', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '0.6/1 KV')),
('TERRA', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '750 V')),
('TERRA', (SELECT tb_list_ci_id FROM tb_list_classe_isol WHERE tb_list_ci_desc = '300 V'));

INSERT INTO tb_list_tools(tb_list_tools_name) VALUES
('OS'),
('Área'),
('Ligações'),
('Motor status'),
('Tipo Partida'),
('Acessorios'),
('Função'),
('Sinais'),
('Gav-Cubs'),
('Equipamentos'),
('Templates Interligados'),
('Sinais de Controle'),
('Transformadores'),
('Cargas Auxiliares'),
('Setup Sinais e Acess'),
('Classe de Isolação'),
('Critério Formação TAG'),
('Códigos-A1MAT'),
('Tipo de Cabo'),
('Tabela Resumo'),
('Lista de Cabos'),
('Contagem de Cabos'),
('Bobinas'),
('Setup Cabos'),
('Lista de Motores-doc'),
('Lista de Cabos-doc'),
('Plano de Corte Cabos-doc'),
('Diagrama de interligação-doc'),
('Lista de Materiais-doc'),
('Memorial de Cálculo-doc'),
('Diagrama Unifilar-doc'),
('Det-Típicos-doc'),
('Diagrama Trifilar-doc'),
('Converter Típicos'),
('Formação dos Cabos');

INSERT INTO tb_tools_hierarchy(tb_th_id_hierarchy, tb_th_id_tool) VALUES
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'OS')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Área')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Ligações')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Motor status')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tipo Partida')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Acessorios')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Função')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Sinais')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Gav-Cubs')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Equipamentos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Templates Interligados')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Sinais de Controle')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Transformadores')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Cargas Auxiliares')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Setup Sinais e Acess')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Classe de Isolação')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Critério Formação TAG')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Códigos-A1MAT')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tipo de Cabo')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tabela Resumo')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Contagem de Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Bobinas')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Setup Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Motores-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Plano de Corte Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama de interligação-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Materiais-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Memorial de Cálculo-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Unifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Det-Típicos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Trifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Converter Típicos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Área')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Ligações')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Motor status')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tipo Partida')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Acessorios')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Função')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Sinais')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Gav-Cubs')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Equipamentos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Templates Interligados')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Sinais de Controle')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Transformadores')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Cargas Auxiliares')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Setup Sinais e Acess')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Classe de Isolação')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Critério Formação TAG')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Códigos-A1MAT')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tipo de Cabo')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Tabela Resumo')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Contagem de Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Bobinas')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Setup Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Motores-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Plano de Corte Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama de interligação-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Materiais-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Memorial de Cálculo-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Unifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Det-Típicos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Trifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Converter Típicos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Equipamentos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Ligações')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Motores-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Plano de Corte Cabos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama de interligação-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Lista de Materiais-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Memorial de Cálculo-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Unifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Det-Típicos-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'USUÁRIO DA DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Diagrama Trifilar-doc')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'GERENTE DE DISCIPLINA'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Formação dos Cabos')),
((SELECT tb_lh_id FROM tb_level_hierarchy WHERE tb_lh_type_user = 'LÍDER DA OS'),(SELECT tb_list_tools_id FROM tb_list_tools WHERE tb_list_tools_name = 'Formação dos Cabos'));

INSERT INTO tb_tipo_alimentacao(tb_tali_nome, tb_tali_desc) VALUES
('PRIN', 'REPRESENTA A ALIMENTAÇÃO PRINCIPAL'),
('AUX', 'REPRESENTA A ALIMENTAÇÃO AUXILIAR'),
('COM', 'REPRESENTA A ALIMENTAÇÃO COMUNICAÇÃO');

INSERT INTO tb_secao_nominal_cabos(tb_sec_nc_mm2) VALUES (0.5), (0.75), (1), (1.5), (2.5), (4), (6), (10), (16),
                                                         (25), (35), (50),( 70), (95), (120), (150), (185),
                                                         (240),( 300),( 400), (500),( 630), (800), (1000);

insert into tb_tipo_doc_detalhes_tipicos(tb_td_dt_nome) values
('ATERRAMENTO'),
('FORÇA E CONTROLE'),
('ALIM. CARGAS ELET'),
('ILUMINAÇÃO'),
('SUPORTES E BANDEJAS');

INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (1.5);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (2.5);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (4);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (6);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (10);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (16);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (25);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (35);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (50);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (70);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (95);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (120);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (150);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (185);
INSERT INTO tb_info_cabos_secao_mm2 (tb_info_cabo_sec_secao) VALUES (240);

INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 4.7, 1);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 5.1, 2);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 5.6, 3);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 6.2, 4);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 7.3, 5);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 8.9, 6);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 10.2, 7);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 12.2, 8);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 14.3, 9);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 16.3, 10);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 18.2, 11);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 20.3, 12);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 22.8, 13);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 24.8, 14);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 1', 28.2, 15);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 8, 1);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 9.1, 2);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 10.1, 3);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 11.2, 4);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 13.3, 5);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 16.6, 6);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 18.9, 7);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 24.5, 8);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 27.7, 9);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 31.9, 10);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 36, 11);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 40.4, 12);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 45.1, 13);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 50, 14);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 2', 56.5, 15);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 8.5, 1);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 9.6, 2);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 10.7, 3);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 11.9, 4);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 14.1, 5);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 17.9, 6);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 20.4, 7);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 25.1, 8);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 29.8, 9);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 34.4, 10);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 38.5, 11);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 43.2, 12);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 49.1, 13);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 53.7, 14);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3', 60.7, 15);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 9.6, 1);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 10.6, 2);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 12.1, 3);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 13.6, 4);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 16.6, 5);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 20.8, 6);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 24.5, 7);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 30.5, 8);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 35.6, 9);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 38.1, 10);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 42.6, 11);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 48.7, 12);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 54.3, 13);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 59.6, 14);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 4', 67.5, 15);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 0, 1);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 13.8, 2);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 15, 3);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 16.2, 4);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 18.5, 5);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 23, 6);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 27.4, 7);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 30.6, 8);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 35.7, 9);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 40, 10);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 44.1, 11);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 49.8, 12);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 55.8, 13);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 60.6, 14);
INSERT INTO tb_info_cabos_secao_mm_diam_externo (tb_info_cabo_sec_diam_ext_formacao, tb_info_cabo_sec_diam_ext_valor, tb_info_cabo_sec_diam_ext_secao) VALUES ('1 x 3 + sh', 68.2, 15);

INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('20 (3/4")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('25 (1")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('40 (1.1/2")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('50 (2")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('65 (2.1/2")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('80 (3")');
INSERT INTO tb_info_cabos_diam_nominal (tb_info_cabo_diam_nom_desc) VALUES ('100 (4")');

INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (26.7, 22.2, 1);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (33.4, 28.1, 2);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (48.3, 42.3, 3);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (60.3, 53.6, 4);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (73, 65.5, 5);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (88.9, 81.4, 6);
INSERT INTO tb_info_cabos_eletroduto_aco_carbono_galv (tb_info_cabo_elet_aco_carb_interno, tb_info_cabo_elet_aco_carb_externo, tb_info_cabo_elet_aco_carb_diam_nominal) VALUES (114.3, 105.8, 7);
