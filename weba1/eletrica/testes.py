equipamentos = ['Equipamento1', 'Equipamento2', 'Equipamento3']
info_erro_miss_bob = 'Erro no equipamento'
bob_prop = 'Propriedades exigidas'

# Gerando a string com uma linha para cada equipamento
equipamentos_str = '\n'.join([f" {equipamento}" for equipamento in equipamentos])

# Inserindo na f-string
#resultado = f'{info_erro_miss_bob}:\n{equipamentos_str};\nEspecificações requeridas: {bob_prop}'

print(f'Ligaçãos dos equipamentos:\n{equipamentos_str}')