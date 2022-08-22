insert into tb_tipo_cabos_mt(tb_tpc_mt_nome_cabo, tb_tpc_mt_material_isolacao, tb_tpc_mt_temp_max_continuo, tb_tpc_mt_temp_max_sobrecarga, tb_tpc_mt_temp_max_curto)
values
('EPR / 90°', 'EPR', 90, 150, 250),
('XLPE / 90°', 'XLPE', 90, 150, 250),
('EPR / 105°', ' EPR 105' 105, 150, 250);


insert into tb_tensao_isol_mt(tb_ten_imt_tensao_max, tb_ten_imt_tensao_min)
VALUES
(3600, 6000),
(6000, 10000),
(8700, 15000),
(12000, 20000),
(15000, 25000),
(20000, 35000),
;

insert into tb_metodo_ref_mt(tb_met_ref_mt_nome, tb_met_ref_mt_unip_espacado, tb_met_ref_mt_unip_justaposto, tb_met_ref_mt_tripolar, tb_met_ref_mt_sol, tb_met_ref_mt_banco_dutos, tb_met_ref_mt_enterrado)
VALUES
('A1',false, true, true, true, false, false),
('A2',false, true, true, true, false, false),
('B1',TRUE, false, false, true, false, false),
('B2',true, false, false, true, false, false),
('C',false, true, true, false, false, FALSE),
('D',true, false, false, false, false, FALSE),
('E',false, true, true, true, false, false),
('F1',false, true, true, false, false, true),
('F2',false, true, true, false, true, true),
('G1',true, true, false, false, false, true),
('G2',true, true, false, false, true, true),
('H',false, true, true, false, false, true),
('I',true, false, false, false, true, true)
;


insert into tb_modo_instalacao_mt(tb_mod_inst_mt_nome, tb_mod_inst_mt_desc, tb_mod_inst_mt_met_inst, tb_mod_inst_mt_ref, tb_mod_inst_mt_ref_sol, tb_mod_inst_mt_path_imagem)
values
('Bandeja Perfurada(Just)', 'Cabos unipolares em formacAo plana, encostados um ao outro, ou cabo ultiplar em
trifólio, afastados de qualquer parede por pelo menos 0.5 vez o diarnetro do cabo, ao ar livre,
em bandeja perfurada', '1', 'A1', 'A2', 'MI1'),
('Bandeja Perfurada(Espa)', 'Cabos unipolares em formação plana, com a superficie de cada cabo espaçada' ||
' da superficie do outro por um diametro do cabo e com o primeiro cabo afastado de qualquer parede per pelo menos 0,3 vez o diarmetro
do cabo, ao ar livre em bandeja perfurada ', '2', 'B1', 'B2', 'MI2'),
('Sobre suportes(Just)', 'Cabos unipolares em forrnacao plana, encostados um ao outro, ou cabo multipolar' ||
' ou cabos unipolares em trifólio, afastados de qualquer parede par pelo menos 0.5 vez o diametro do cabo,' ||
' ao ar livre, sobre suportes horizontais eletrocalha aramada ou tela', '3', 'A1', 'A2', 'MI3'),
('Sobre suportes(Espa)', 'Cabos unipolares em formacao plana, com a superficie de cada cabo espacada' ||
' da superficie do outro por um diametro do cabo e com o primeiro cabo afastado de qualquer parede por ' ||
'pelo menos 0.3 vez o diametro do cabo, ao ar livre, sobre suportes horizontais, eletrocalha aramada ou tela
', '4', 'B1', 'B2', 'MI4'),
('Leito(Just)', 'Cabos unipolares em formação plana encostados um ao outro, ou cabo multipolar ou cabos unipolares' ||
' em trifolio, afastados de qualquer parede por pelo menos 0,5 vez o diametro do cabo, ao ar livre, sobre suportes' ||
' horizontals em leito', '5', 'A1', 'A2', 'MI5'),
('Leito(Espa)', 'Cabos unipolares ern formação plana, com a superficie de cada cabo
 espaçada da superficie do outro por um diametro do cabo e com o primeiro cabo afastado de qualquer parede ' ||
'por pelo menos 0,3 vez o diametro do cabo, ao ar livre sobre suportes horizontals em leito
', '6', 'B1', 'B2', 'MI6'),
('Autossustentado', 'Cabo multiplexado, autossustentado ao ar livre', '7', 'A1', 'A2', 'MI7'),
('Canaleta Fechada(Just)', 'Cabos unipolares justapostos (na horizontal ou em trifólio) e cabos tripolares ' ||
'em canaletas fechadas no solo', '8', 'C', NULL, 'MI8'),
('Canaleta Fechada(Espa)', 'Cabos unipolares espaçados em canaletas fechadas no solo', '9', 'D', NULL, 'MI9'),
('Eletroduto ar livre(Just)', 'Cabos unipolares justapostos (na horizontal ou em trifolio) em eletroduto ao ar livre', '10', 'E', NULL, 'MI10'),
('Eletroduto ar livre(Espa)', 'Cabos tripolares em eletroduto ao ar Iivre', '11', 'E', NULL, 'MI11'),
('Eletroduto enterrado(Just)', 'Cabos unipolares em eletroduto diretamente enterrado', '12', 'F1', NULL, 'MI12'),
('Eletroduto enterrado(Espa)', 'Cabos tripolares em eletroduto diretamente enterrado', '13', 'F1', NULL, 'MI13'),
('Eletroduto em concreto(Just)', 'Cabos unipolares em eletroduto embutido em concreto e eterrado no solo', '14', 'F2', NULL, 'MI14'),
('Eletroduto em concreto(Espa)', 'Cabos tripolares em eletroduto embutido em concreto e eterrado no solo', '15', 'F2', NULL, 'MI15'),
('Eletrodutos espaçados', 'Cabos unipolares em eletrodutos enterrados e espacados um cabo por eletroduto não condutor', '16', 'G1', NULL, 'MI16'),
('Banco de dutos', 'Cabos unipolares em eletrodutos enterrados e espacados um cabo por eletroduto não condutor', '17', 'G1', NULL, 'MI17'),
('Diretamente enterrado (Plan Just)', 'Cabos unipolares em formação plana e em contato diretamente enterrados', '18', 'H', NULL, 'MI18'),
('Diretamente enterrado (Trifolio)', 'Cabos unipolares em  formação trifólio e em contato diretamente enterrados', '19', 'H', NULL, 'MI19'),
('Diretamente enterrado (Tripolar)', 'Cabo tripolar diretamente enterrado', '20', 'H', NULL, 'MI20'),
('Diretamente enterrado (Espaçado)', 'Cabos unipolares espaçados, diretamente enterrados', '21', 'I', NULL, 'MI21')
;

insert into tb_fator_correcao_temperatura_mt(tb_fat_cort_mt_material_isol, tb_fat_cort_mt_temperatura, tb_fat_cort_mt_fator, tb_fat_cort_mt_ambiente)
values
('EPR', 10, 1.15, 'ABRIGADO'),
('EPR', 15, 1.12, 'ABRIGADO'),
('EPR', 20, 1.08, 'ABRIGADO'),
('EPR', 25, 1.04, 'ABRIGADO'),
('EPR', 30, 1.00, 'ABRIGADO'),
('EPR', 35, 0.96, 'ABRIGADO'),
('EPR', 40, 0.91, 'ABRIGADO'),
('EPR', 45, 0.87, 'ABRIGADO'),
('EPR', 50, 0.82, 'ABRIGADO'),
('EPR', 55, 0.76, 'ABRIGADO'),
('EPR', 60, 0.71, 'ABRIGADO'),
('EPR', 65, 0.65, 'ABRIGADO'),
('EPR', 70, 0.58, 'ABRIGADO'),
('EPR', 75, 0.50, 'ABRIGADO'),
('EPR', 80, 0.41, 'ABRIGADO'),

('XLPE', 10, 1.15, 'ABRIGADO'),
('XLPE', 15, 1.12, 'ABRIGADO'),
('XLPE', 20, 1.08, 'ABRIGADO'),
('XLPE', 25, 1.04, 'ABRIGADO'),
('XLPE', 30, 1.00, 'ABRIGADO'),
('XLPE', 35, 0.96, 'ABRIGADO'),
('XLPE', 40, 0.91, 'ABRIGADO'),
('XLPE', 45, 0.87, 'ABRIGADO'),
('XLPE', 50, 0.82, 'ABRIGADO'),
('XLPE', 55, 0.76, 'ABRIGADO'),
('XLPE', 60, 0.71, 'ABRIGADO'),
('XLPE', 65, 0.65, 'ABRIGADO'),
('XLPE', 70, 0.58, 'ABRIGADO'),
('XLPE', 75, 0.50, 'ABRIGADO'),
('XLPE', 80, 0.41, 'ABRIGADO'),

('EPR 105', 10, 1.13, 'ABRIGADO'),
('EPR 105', 15, 1.10, 'ABRIGADO'),
('EPR 105', 20, 1.06, 'ABRIGADO'),
('EPR 105', 25, 1.03, 'ABRIGADO'),
('EPR 105', 30, 1.00, 'ABRIGADO'),
('EPR 105', 35, 0.97, 'ABRIGADO'),
('EPR 105', 40, 0.93, 'ABRIGADO'),
('EPR 105', 45, 0.89, 'ABRIGADO'),
('EPR 105', 50, 0.86, 'ABRIGADO'),
('EPR 105', 55, 0.82, 'ABRIGADO'),
('EPR 105', 60, 0.77, 'ABRIGADO'),
('EPR 105', 65, 0.73, 'ABRIGADO'),
('EPR 105', 70, 0.68, 'ABRIGADO'),
('EPR 105', 75, 0.63, 'ABRIGADO'),
('EPR 105', 80, 0.58, 'ABRIGADO'),

('EPR', 10, 1.15, 'EXPOSTO'),
('EPR', 15, 1.12, 'EXPOSTO'),
('EPR', 20, 1.08, 'EXPOSTO'),
('EPR', 25, 1.04, 'EXPOSTO'),
('EPR', 30, 1.00, 'EXPOSTO'),
('EPR', 35, 0.92, 'EXPOSTO'),
('EPR', 40, 0.83, 'EXPOSTO'),
('EPR', 45, 0.73, 'EXPOSTO'),
('EPR', 50, 0.62, 'EXPOSTO'),
('EPR', 55, 0.49, 'EXPOSTO'),

('XLPE', 10, 1.15, 'EXPOSTO'),
('XLPE', 15, 1.12, 'EXPOSTO'),
('XLPE', 20, 1.08, 'EXPOSTO'),
('XLPE', 25, 1.04, 'EXPOSTO'),
('XLPE', 30, 1.00, 'EXPOSTO'),
('XLPE', 35, 0.92, 'EXPOSTO'),
('XLPE', 40, 0.83, 'EXPOSTO'),
('XLPE', 45, 0.73, 'EXPOSTO'),
('XLPE', 50, 0.62, 'EXPOSTO'),
('XLPE', 55, 0.49, 'EXPOSTO'),

('EPR 105', 10, 1.13, 'EXPOSTO'),
('EPR 105', 15, 1.10, 'EXPOSTO'),
('EPR 105', 20, 1.06, 'EXPOSTO'),
('EPR 105', 25, 1.03, 'EXPOSTO'),
('EPR 105', 30, 1.00, 'EXPOSTO'),
('EPR 105', 35, 0.94, 'EXPOSTO'),
('EPR 105', 40, 0.88, 'EXPOSTO'),
('EPR 105', 45, 0.82, 'EXPOSTO'),
('EPR 105', 50, 0.75, 'EXPOSTO'),
('EPR 105', 55, 0.68, 'EXPOSTO'),
('EPR 105', 60, 0.60, 'EXPOSTO'),
('EPR 105', 65, 0.51, 'EXPOSTO'),
('EPR 105', 70, 0.40, 'EXPOSTO'),
('EPR 105', 75, 0.25, 'EXPOSTO'),

('EPR', 10, 1.07, 'ENTERRADO'),
('EPR', 15, 1.04, 'ENTERRADO'),
('EPR', 20, 1.00, 'ENTERRADO'),
('EPR', 25, 0.96, 'ENTERRADO'),
('EPR', 30, 0.93, 'ENTERRADO'),
('EPR', 35, 0.89, 'ENTERRADO'),
('EPR', 40, 0.85, 'ENTERRADO'),
('EPR', 45, 0.80, 'ENTERRADO'),
('EPR', 50, 0.76, 'ENTERRADO'),
('EPR', 55, 0.71, 'ENTERRADO'),
('EPR', 60, 0.65, 'ENTERRADO'),
('EPR', 65, 0.60, 'ENTERRADO'),
('EPR', 70, 0.53, 'ENTERRADO'),
('EPR', 75, 0.46, 'ENTERRADO'),
('EPR', 80, 0.38, 'ENTERRADO'),

('XLPE', 10, 1.07, 'ENTERRADO'),
('XLPE', 15, 1.04, 'ENTERRADO'),
('XLPE', 20, 1.00, 'ENTERRADO'),
('XLPE', 25, 0.96, 'ENTERRADO'),
('XLPE', 30, 0.93, 'ENTERRADO'),
('XLPE', 35, 0.89, 'ENTERRADO'),
('XLPE', 40, 0.85, 'ENTERRADO'),
('XLPE', 45, 0.80, 'ENTERRADO'),
('XLPE', 50, 0.76, 'ENTERRADO'),
('XLPE', 55, 0.71, 'ENTERRADO'),
('XLPE', 60, 0.65, 'ENTERRADO'),
('XLPE', 65, 0.60, 'ENTERRADO'),
('XLPE', 70, 0.53, 'ENTERRADO'),
('XLPE', 75, 0.46, 'ENTERRADO'),
('XLPE', 80, 0.38, 'ENTERRADO'),

('EPR 105', 10, 1.06, 'ENTERRADO'),
('EPR 105', 15, 1.03, 'ENTERRADO'),
('EPR 105', 20, 1.00, 'ENTERRADO'),
('EPR 105', 25, 0.97, 'ENTERRADO'),
('EPR 105', 30, 0.94, 'ENTERRADO'),
('EPR 105', 35, 0.91, 'ENTERRADO'),
('EPR 105', 40, 0.87, 'ENTERRADO'),
('EPR 105', 45, 0.84, 'ENTERRADO'),
('EPR 105', 50, 0.80, 'ENTERRADO'),
('EPR 105', 55, 0.77, 'ENTERRADO'),
('EPR 105', 60, 0.73, 'ENTERRADO'),
('EPR 105', 65, 0.69, 'ENTERRADO'),
('EPR 105', 70, 0.64, 'ENTERRADO'),
('EPR 105', 75, 0.59, 'ENTERRADO'),
('EPR 105', 80, 0.54, 'ENTERRADO')
;
insert into tb_fator_correcao_terra_mt (tb_fat_cor_te_mt_resistividade_termica, tb_fat_cor_te_mt_ref, tb_fat_cor_te_mt_fator)
values
(1, 'F1', 1.24),
(1, 'F2', 1.14),
(1, 'G1', 1.31),
(1, 'G2', 1.15),
(1, 'H', 1.45),
(1, 'I', 1.44),

(1.5, 'F1', 1.14),
(1.5, 'F2', 1.09),
(1.5, 'G1', 1.18),
(1.5, 'G2', 1.09),
(1.5, 'H', 1.23),
(1.5, 'I', 1.23),

(2, 'F1', 1.06),
(2, 'F2', 1.04),
(2, 'G1', 1.08),
(2, 'G2', 1.04),
(2, 'H', 1.09),
(2, 'I', 1.09),

(2.5, 'F1', 1.0),
(2.5, 'F2', 1.0),
(2.5, 'G1', 1.0),
(2.5, 'G2', 1.0),
(2.5, 'H', 1.0),
(2.5, 'I', 1.0),

(3, 'F1', 0.93),
(3, 'F2', 0.94),
(3, 'G1', 0.93),
(3, 'G2', 0.94),
(3, 'H', 0.91),
(3, 'I', 0.91),

(4, 'F1', 0.83),
(4, 'F2', 0.85),
(4, 'G1', 0.82),
(4, 'G2', 0.85),
(4, 'H', 0.80),
(4, 'I', 0.80),
;
