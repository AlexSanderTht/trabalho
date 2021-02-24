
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

CREATE FUNCTION dbo.func_convert_id_os( @num_os varchar(50))
returns INT
as
Begin
	DECLARE @num_os_return INT;
	declare @var table(tb_id_os INT, tb_num_os VARCHAR(50));
	Insert into @var (tb_id_os, tb_num_os) (SELECT tb_os_id, tb_os_num_os FROM OPENQUERY([devel.a1.ind.br],'SELECT tb_os_id, tb_os_num_os FROM db_intranet.tb_os '));
	SELECT @num_os_return = tb_id_os FROM @var where tb_num_os = @num_os
	return @num_os_return
end;
