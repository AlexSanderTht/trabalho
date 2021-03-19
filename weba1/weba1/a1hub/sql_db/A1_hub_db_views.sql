create view vw_tubulacao as
select dbo.func_convert_id_os(tb_pm_id_os) as num_os,
case
	when tb_pm_type = 'T' THEN
	PM.tb_pm_area + '-' + PM.tb_pm_fluid +'-' + PM.tb_pm_sequential +
	'-'+ PM.tb_pm_type + '-'+PP.[tb_pp_diameter]+ '-'+ PP.[tb_pp_spec]
	+ '-' + PP.[tb_pp_suffix]
	ELSE
	PM.tb_pm_area + '-' + PM.tb_pm_fluid +'-' + PM.tb_pm_sequential +
	'-'+PP.[tb_pp_diameter]+ '-'+ PP.[tb_pp_spec] + '-' + PP.[tb_pp_suffix]
end AS tag_pipe
from dbo.tb_pipe_main as PM
inner join dbo.tb_pipe_part as PP
ON PP.tb_pp_id_pm = PM.tb_pm_id
go

create VIEW vw_sistema_flex as
select [dbo].[func_convert_id_os](sf.tb_sf_id_os) as id_os, sf.tb_sf_name as sistema, wsf.tb_wsf_total_lines as linhas_totais,
wsf.tb_wsf_calc_lines as linhas_calculo, wsf.tb_wsf_project as projeto,F1.date_f1 as liberado_f1,
wsf.tb_wsf_rework as retrabalho, F2.date_f2 AS em_analise_f2, F3.date_f3 as calculado_f3,
F4.date_f4 as ajustado_f4, wsf.[tb_wsf_conn_sf] as conexao, wsf.tb_wsf_observ as observacao,
sf.tb_sf_rev as revisao, wsf.tb_wsf_hyd as hyd, wsf.tb_wsf_sus as sus, wsf.tb_wsf_exp as expo,
wsf.tb_wsf_ope as ope, wsf.tb_wsf_freq_1 as f1, wsf.tb_wsf_notes as comentarios, wsf.tb_wsf_link as link
from tb_system_flex as sf
INNER JOIN tb_work_system_flex as wsf
on wsf.tb_wsf_id_sf = sf.tb_sf_id
LEFT JOIN
(select sf.tb_sf_id as id_sf_f1, format(sft.tb_sft_time_update, 'dd-MM-yy') as date_f1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
where st.tb_st_work_status = 'Liberado para cálculo (F1)') AS F1
ON F1.id_sf_f1 = sf.tb_sf_id
LEFT JOIN
(select sf.tb_sf_id as id_sf_f2, format(sft.tb_sft_time_update, 'dd-MM-yy') as date_f2 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
where st.tb_st_work_status = 'Em análise (F2)') AS F2
ON F2.id_sf_f2 = sf.tb_sf_id
LEFT JOIN
(select sf.tb_sf_id as id_sf_f3, format(sft.tb_sft_time_update, 'dd-MM-yy') as date_f3 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
where st.tb_st_work_status = 'Calculado (F3)') AS F3
ON F3.id_sf_f3 = sf.tb_sf_id
LEFT JOIN
(select sf.tb_sf_id as id_sf_f4, format(sft.tb_sft_time_update, 'dd-MM-yy') as date_f4 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
where st.tb_st_work_status = 'Tubulação ajustada (F4)') AS F4
ON F4.id_sf_f4 = sf.tb_sf_id

go


create view vw_linhas as
select [dbo].[func_convert_id_os](sf.tb_sf_id_os) as os, sf.tb_sf_name as sistema, pf.tb_pf_tag_flex as tag_flex,  pf.tb_pf_design_temperature as temperatura_design,
pf.tb_pf_design_pressure as pressao_design, pf.[tb_pf_operation_temperature] as temperatura_operacao, pf.[tb_pf_operation_pressure] as pressao_operacao, pf.tb_pf_remark as remark,
[tb_pf_test_pressure] as test_pressure, st.tb_st_work_status as status_flex
from tb_pipe_flex as pf
inner JOIN tb_system_flex as sf
on pf.tb_pf_id_sf = sf.tb_sf_id

inner join (select sft_aux.tb_sft_id_sf, sft.tb_sft_id_st as st_id from (select sft.tb_sft_id_sf, max(sft.tb_sft_time_update) as time_up from tb_system_flex_time as sft inner join tb_system_flex as sf on sf.tb_sf_id = sft.tb_sft_id_sf group by sft.tb_sft_id_sf) as sft_aux
left join tb_system_flex_time as sft on sft.tb_sft_id_sf = sft_aux.tb_sft_id_sf and sft_aux.time_up = sft.tb_sft_time_update
)as stt
ON stt.tb_sft_id_sf = sf.tb_sf_id
inner join tb_status as st
on st.tb_st_id = stt.st_id

go
