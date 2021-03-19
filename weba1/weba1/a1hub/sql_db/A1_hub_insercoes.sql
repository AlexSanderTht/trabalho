
--------------------- insercoes depende da criacao previa das funcoes ----------------------------
INSERT INTO dbo.tb_type_of_ctrl VALUES(dbo.func_convert_os_id('2121'), 1,2);

INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P0','Linha criada vazia','5%',1,0.05);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P1','Modelagem preliminar','20%',1, 0.20);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P2','Suportação básica. Liberada para Imt preliminar','40%',1,0.40);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P3','Modelagem certificada. Liberada para flexibilidade e review','70%',1,0.70);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P4','Suportação certificada. Liverada para Imt para compra','95%',1,0.95);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P5','Linha concluida','100%',1,1.0);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','P7','Linha existente','100%',1,1.0);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','NOT CONTROLLED','Não controlado','0%',1,0.0);
INSERT INTO dbo.tb_status VALUES('TUBULAÇÃO','EXISTING PIPE','Linha existente','100%',1,1.0);

--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','E0','OK, estudo concluído','60%',2,0.6);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','E1','Em estudo','60%',2,0.6);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F0','Aguardando Tubulação (F0)','5%',2,0.05);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F1.1','Liberado para cálculo (F1)','25%',2,0.25);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F1.2','Para revisão (F1)','50%',2,0.5);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F2','Em análise (F2)','60%',2,0.6);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F3','Calculado (F3)','95%',2,0.95);
--INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','F4','Tubulação ajustada (F4)','100%',2,1.0);

INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','OK, estudo concluído','OK, estudo concluído','60%',2,0.6);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Em estudo','Em estudo','60%',2,0.6);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Aguardando Tubulação (F0)','Aguardando Tubulação','5%',2,0.05);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Liberado para cálculo (F1)','Liberado para cálculo','25%',2,0.25);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Para revisão (F1)','Para revisão','50%',2,0.5);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Em análise (F2)','Em análise','60%',2,0.6);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Calculado (F3)','Calculado','95%',2,0.95);
INSERT INTO dbo.tb_status VALUES ('FLEXIBILIDADE','Tubulação ajustada (F4)','Tubulação ajustada','100%',2,1.0);