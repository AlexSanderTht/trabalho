from datetime import datetime
from openpyxl import load_workbook
import os
from weba1.settings import BASE_DIR
app_name = 'calc_cabos'


def a1calc(sem_motor=False, **kwargs):
    """
    Descrever sua função
    @param sem_motor:bool() -> True para sem_motor, False para com_motor
    @param kwargs: dict() -> {'maneira_instalar': 'val', 'sistema': 'val', 'cabo': 'val'}
    @return:
    """
    if not sem_motor:
        ws_com_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "com_motor.xlsx"
        com_motor = load_workbook(ws_com_motor)
        ws = com_motor.active
    else:
        ws_sem_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "sem_motor.xlsx"
        sem_motor = load_workbook(ws_sem_motor)
        ws = sem_motor.active
    index_projeto = 'C4'
    ws[index_projeto] = kwargs['projeto']
    index_circuito = 'C5'
    ws[index_circuito] = kwargs['circuito']
    index_maneira_instalar = 'G8'
    ws[index_maneira_instalar] = kwargs['maneira_instalar']
    index_sistema = 'G9'
    ws[index_sistema] = kwargs['sistema']
    index_cabo = 'G10'
    ws[index_cabo] = kwargs['cabo']
    index_num_condutores = 'G11'
    ws[index_num_condutores] = kwargs['num_condutores']
    index_secao_nominal = 'G12'
    ws[index_secao_nominal] = kwargs['secao_nominal']
    index_secao_minima = 'G13'
    ws[index_secao_minima] = kwargs['secao_minima']
    index_temperatura_ambiente = 'G14'
    ws[index_temperatura_ambiente] = kwargs['temperatura_ambiente']
    index_verif_sobrecarga = 'G15'
    ws[index_verif_sobrecarga] = kwargs['verif_sobrecarga']
    index_comp_circuito = 'G16'
    ws[index_comp_circuito] = kwargs['comp_circuito']
    index_queda_tensao_max = 'G17'
    ws[index_queda_tensao_max] = kwargs['queda_tensao_max']
    index_tensao_fase = 'G18'
    ws[index_tensao_fase] = kwargs['tensao_fase']
    index_fator_correcao = 'G19'
    ws[index_fator_correcao] = kwargs['fator_correcao']
    index_corrente_presumida = 'G20'
    ws[index_corrente_presumida] = kwargs['corrente_presumida']
    if not sem_motor:
        index_qtd_motores_iguais = 'B24'
        ws[index_qtd_motores_iguais] = kwargs['qtd_motores_iguais']
        index_corrente_nominal = 'C24'
        ws[index_corrente_nominal] = kwargs['corrente_nominal']
        index_fator_potencia_regime = 'D24'
        ws[index_fator_potencia_regime] = kwargs['fator_potencia_regime']
        index_considera_partida = 'E24'
        ws[index_considera_partida] = kwargs['considera_partida']
        index_potencia_cv = 'F24'
        ws[index_potencia_cv] = kwargs['potencia_cv']
        index_corrente_partida = 'G24'
        ws[index_corrente_partida] = kwargs['corrente_partida']
        index_fator_potencia_partida = 'H24'
        ws[index_fator_potencia_partida] = kwargs['fator_potencia_partida']
        index_corrente_circuito_partida = 'G28'
        ws[index_corrente_circuito_partida] = kwargs['corrente_circuito_partida']
        index_fator_potencia_circuito_partida = 'G29'
        ws[index_fator_potencia_circuito_partida] = kwargs['fator_potencia_circuito_partida']
        index_corrente_circuito_regime = 'G26'
        ws[index_corrente_circuito_regime] = kwargs['corrente_circuito_regime']
        index_fator_potencia_circuito_regime = 'G27'
        ws[index_fator_potencia_circuito_regime] = kwargs['fator_potencia_circuito_regime']
        index_fator_demanda = 'G30'
        ws[index_fator_demanda] = kwargs['fator_demanda']
        index_secao_nomi_condutores = 'G33'
        ws[index_secao_nomi_condutores] = kwargs['secao_nomi_condutores']
        index_criterio_dimensionamento = 'G34'
        ws[index_criterio_dimensionamento] = kwargs['criterio_dimensionamento']
        index_capacidade_conducao_corrente = 'G35'
        ws[index_capacidade_conducao_corrente] = kwargs['capacidade_conducao_corrente']
        index_fator_correcao_agrupamento = 'G36'
        ws[index_fator_correcao_agrupamento] = kwargs['fator_correcao_agrupamento']
        index_fator_correcao_temperatura = 'G37'
        ws[index_fator_correcao_temperatura] = kwargs['fator_correcao_temperatura']
        index_resistencia_ca = 'G38'
        ws[index_resistencia_ca] = kwargs['resistencia_ca']
        index_reatancia_indutiva = 'G39'
        ws[index_reatancia_indutiva] = kwargs['reatancia_indutiva']
        index_queda_tensao_efetiva = 'G40'
        ws[index_queda_tensao_efetiva] = kwargs['queda_tensao_efetiva']
    else:
        index_corrente_circuito_regime = 'G22'
        ws[index_corrente_circuito_regime] = kwargs['corrente_circuito_regime']
        index_fator_potencia_circuito_regime = 'G23'
        ws[index_fator_potencia_circuito_regime] = kwargs['fator_potencia_circuito_regime']
        index_fator_demanda = 'G24'
        ws[index_fator_demanda] = kwargs['fator_demanda']
        index_secao_nomi_condutores = 'G27'
        ws[index_secao_nomi_condutores] = kwargs['secao_nomi_condutores']
        index_criterio_dimensionamento = 'G28'
        ws[index_criterio_dimensionamento] = kwargs['criterio_dimensionamento']
        index_capacidade_conducao_corrente = 'G29'
        ws[index_capacidade_conducao_corrente] = kwargs['capacidade_conducao_corrente']
        index_fator_correcao_agrupamento = 'G30'
        ws[index_fator_correcao_agrupamento] = kwargs['fator_correcao_agrupamento']
        index_fator_correcao_temperatura = 'G31'
        ws[index_fator_correcao_temperatura] = kwargs['fator_correcao_temperatura']
        index_resistencia_ca = 'G32'
        ws[index_resistencia_ca] = kwargs['resistencia_ca']
        index_reatancia_indutiva = 'G33'
        ws[index_reatancia_indutiva] = kwargs['reatancia_indutiva']
        index_queda_tensao_efetiva = 'G34'
        ws[index_queda_tensao_efetiva] = kwargs['queda_tensao_efetiva']
    if not sem_motor:
        hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        arquivo = os.path.splitext(ws_com_motor)
        file_name = r'C:\\A1Fer\\htdocs\Temp\\' + 'A1Calc_' + hora + arquivo[1]
        com_motor.save(str(file_name))
    else:
        hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        arquivo = os.path.splitext(ws_sem_motor)
        file_name = r'C:\\A1Fer\\htdocs\Temp\\' + 'A1Calc_' + hora + arquivo[1]
        sem_motor.save(str(file_name))
    return file_name


kwargs = {
    'projeto': '-',
    'circuito': '-',
    'maneira_instalar': '-',
    'sistema': '-',
    'cabo': '-',
    'num_condutores': '-',
    'secao_nominal': '-',
    'secao_minima': '-',
    'temperatura_ambiente': '-',
    'verif_sobrecarga': '-',
    'comp_circuito': '-',
    'queda_tensao_max': '-',
    'tensao_fase': '-',
    'fator_correcao': '-',
    'corrente_presumida': '-',
    'qtd_motores_iguais': '-',
    'corrente_nominal': '-',
    'fator_potencia_regime': '-',
    'considera_partida': '-',
    'potencia_cv': '-',
    'corrente_partida': '-',
    'fator_potencia_partida': '-',
    'corrente_circuito_regime': '-',
    'fator_potencia_circuito_regime': '-',
    'corrente_circuito_partida': '-',
    'fator_potencia_circuito_partida': '-',
    'fator_demanda': '-',
    'secao_nomi_condutores': '-',
    'criterio_dimensionamento': '-',
    'capacidade_conducao_corrente': '-',
    'fator_correcao_agrupamento': '-',
    'fator_correcao_temperatura': '-',
    'resistencia_ca': '-',
    'reatancia_indutiva': '-',
    'queda_tensao_efetiva': '-',
}
