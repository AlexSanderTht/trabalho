# Utilitários para configuração do projeto WebA1

def unpack_kwargs(kwargs, default=None):
    """
    Função que desempacota kwargs.
    Args:
        kwargs ⇾ Dicionário de argumentos. (Dicionário)
        key ⇾ Chave a ser buscada. (String)
        ‘default’ ⇾ Valor padrão caso a chave não exista. (Qualquer tipo)
    Returns:
        value ⇾ Valor da chave ou valor padrão. (Qualquer tipo)
    """
    try:
        for key, value in kwargs.items():
            print(f"Chave: {key}, Valor: {value}")
        print()
    except Exception as e:
        print(e)