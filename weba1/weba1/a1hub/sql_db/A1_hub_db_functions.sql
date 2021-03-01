
----------------- conexao ao devel.a1.ind.br do sqlserver ----------------------
EXEC master.dbo.sp_addlinkedserver
@server = N'devel.a1.ind.br'
,@srvproduct= N'MySQL'
,@provider=N'MSDASQL'
,@provstr=N'Driver={MySQL ODBC 5.3 ANSI Driver};DATABASE=db_intranet;PWD=lembrei;UID=root;SERVER=devel.a1.ind.br'
GO

EXEC master.dbo.sp_serveroption @server=N'devel.a1.ind.br', @optname=N'rpc', @optvalue=N'true'
GO
EXEC master.dbo.sp_serveroption @server=N'devel.a1.ind.br', @optname=N'rpc out', @optvalue=N'true'
GO

----------------- funcao convert_id_os -----------------------------
---- Recebe um numero de os e retorna o id na intranet dessa OS

CREATE FUNCTION dbo.func_convert_os_id( @num_os varchar(50))
returns INT
as
Begin
	DECLARE @num_os_return INT;
	declare @var table(tb_id_os INT, tb_num_os VARCHAR(50))
	Insert into @var (tb_id_os, tb_num_os) (SELECT tb_os_id, tb_os_num_os FROM OPENQUERY([devel.a1.ind.br],'SELECT tb_os_id, tb_os_num_os FROM db_intranet.tb_os '))
	SELECT @num_os_return = tb_id_os FROM @var where tb_num_os = @num_os
	return @num_os_return
end;
go

----------------- funcao convert_os_id -----------------------------
---- Recebe um id de os e retorna o o numero dessa OS

create FUNCTION dbo.func_convert_id_os( @num_id varchar(50))
returns varchar(50)
as
Begin
	DECLARE @num_id_return VARCHAR(50);
	declare @var table(tb_id_os INT, tb_num_os VARCHAR(50))
	Insert into @var (tb_id_os, tb_num_os) (SELECT tb_os_id, tb_os_num_os FROM OPENQUERY([devel.a1.ind.br],'SELECT tb_os_id, tb_os_num_os FROM db_intranet.tb_os '))
	SELECT @num_id_return = tb_num_os FROM @var where tb_id_os = @num_id
	return @num_id_return
end;

CREATE PROCEDURE dbo.pro_insert_system_flex @num_os varchar(20), @name_system varchar(50), @linhas_totais as INT, @linhas_calculo INT,
@projeto varchar(5), @liberado_f1 varchar(10), @retrabalho VARCHAR(10), @em_analise_f2 VARCHAR(10), @calculado_f3 VARCHAR(10),
@ajustado_f4 VARCHAR(10), @conexao varchar(10) , @observacao text, @revisao INT, @hyd varchar(5), @sus varchar(5), @expo varchar(5),
@ope varchar(5), @f1 varchar(5), @comentarios text, @link varchar(1024), @status as varchar(50)
as
Begin

	declare @system_flex varchar(50)
	declare @system_flex_id INT
	declare @status_id INT

	select @system_flex= tb_sf_name from dbo.tb_system_flex where tb_sf_name =  @name_system and tb_sf_rev = @revisao
	IF @system_flex = NULL
	begin
		BEGIN TRANSACTION insert_flex
			BEGIN TRY

				INSERT INTO tb_system_flex(tb_sf_id_os, tb_sf_name, tb_sf_rev) VALUES (dbo.func_convert_os_id(@num_os), @name_system, @revisao);
				SELECT @system_flex_id = tb_sf_id from tb_system_flex where tb_sf_id_os = dbo.func_convert_os_id(@num_os) and tb_sf_name = @name_system and tb_sf_rev = @revisao;
				SELECT @status_id = tb_st_id from tb_status where tb_st_work_status =  @status;
				if @status_id = NULL
					raiserror ('Valor de status inválido',1,1);
				insert into tb_system_flex_time(tb_sft_id_st, tb_sft_id_sf, tb_sft_time_update) values (@status_id, @system_flex_id, CURRENT_TIMESTAMP)

				insert into tb_work_system_flex(tb_wsf_id_sf, tb_wsf_total_lines,
					tb_wsf_calc_lines, tb_wsf_project, tb_wsf_release_F1,
					tb_wsf_rework, tb_wsf_analyzing_F2, tb_wsf_calculating_F3,
					tb_wsf_adjusting_F4, [tb_wsf_conn_sf], tb_wsf_observ,
					tb_sf_rev, tb_wsf_hyd, tb_wsf_sus, tb_wsf_exp,
					tb_wsf_ope, tb_wsf_freq_1, tb_wsf_notes, tb_wsf_link)
				values(@system_flex_id,@linhas_totais, @linhas_calculo, @projeto, @liberado_f1, @retrabalho, @em_analise_f2, @calculado_f3,
						@ajustado_f4, @conexao, @observacao, @revisao, @hyd, @sus, @expo, @ope, @f1, @comentarios, @link);
				COMMIT;
			END TRY

			BEGIN CATCH
				ROLLBACK;
			END CATCH
	end
	ELSE
	BEGIN
		BEGIN TRANSACTION insert_flex
			BEGIN TRY

				SELECT @system_flex_id = tb_sf_id from tb_system_flex where tb_sf_id_os = dbo.func_convert_os_id(@num_os) and tb_sf_name = @name_system and tb_sf_rev = @revisao;
				SELECT @status_id = tb_st_id from tb_status where tb_st_work_status =  @status;
				if @status_id = NULL
					raiserror ('Valor de status inválido',1,1);
				SELECT tb_sft_id
				insert into tb_system_flex_time(tb_sft_id_st, tb_sft_id_sf, tb_sft_time_update) values (@status_id, @system_flex_id, CURRENT_TIMESTAMP)

				UPDATE into tb_work_system_flex(tb_wsf_id_sf, tb_wsf_total_lines,
					tb_wsf_calc_lines, tb_wsf_project, tb_wsf_release_F1,
					tb_wsf_rework, tb_wsf_analyzing_F2, tb_wsf_calculating_F3,
					tb_wsf_adjusting_F4, [tb_wsf_conn_sf], tb_wsf_observ,
					tb_sf_rev, tb_wsf_hyd, tb_wsf_sus, tb_wsf_exp,
					tb_wsf_ope, tb_wsf_freq_1, tb_wsf_notes, tb_wsf_link)
				values(@system_flex_id,@linhas_totais, @linhas_calculo, @projeto, @liberado_f1, @retrabalho, @em_analise_f2, @calculado_f3,
						@ajustado_f4, @conexao, @observacao, @revisao, @hyd, @sus, @expo, @ope, @f1, @comentarios, @link);
				COMMIT;
			END TRY

			BEGIN CATCH
				ROLLBACK;
			END CATCH
	END
end;
go

