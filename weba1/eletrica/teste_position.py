bandejas = {'bdj_1': 45.0, 'bdj_2':19, 'bdj_3': 10}
list_pd = [1, 2, 3]
dict_info = {0: [54, 108, 54], 1: [54, 88, 54], 2: [54, 68, 54]}

for i, qtd_bandejas in enumerate(list_pd):
    for j in range(qtd_bandejas):
        if i in dict_info:
            # Pega o último item da lista que corresponde ao tamanho da linha e divide pela quantidade
            centro_bandeja = dict_info[i][-1] / qtd_bandejas

            # Verifica qual a Bandeja/Eletrocalha compatível
            valor_bandeja_proxima = max([i for i in bandejas.values() if (centro_bandeja - i) > 0])

            # Pega a chave referente ao nome do bloco
            nome_bandeja = [key for key, value in bandejas.items() if value == valor_bandeja_proxima]

            # Pega a metade do resto da Bandeja/Eletrocalha
            resto = (centro_bandeja - valor_bandeja_proxima)

            if j == 0:
                # Se for o primeiro loop, adiciona apenas o valor_medio_restante ao start_point_x
                coordenada_start_block = dict_info[i][0] + (resto / 2)

            else:
                # Se não, adiciona o valor_medio_restante e o centro_bandeja ao start_point_x
                coordenada_start_block = dict_info[i][0] + (resto / 2) + centro_bandeja * j

            # Com base no segundo item do dicionário(end_point_x), subtrai do resto
            coordenada_end_block = coordenada_start_block + valor_bandeja_proxima

            print(f"({coordenada_start_block}, {coordenada_end_block})")