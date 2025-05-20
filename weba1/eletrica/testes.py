import pandas as pd


try:
    old = pd.DataFrame({
        'ID_CABO':  [     2,      3,      4,    5],
        'TAG_CABO': ['TAG2', 'TAG3', 'TAG4.1',   'TAG4.2'],
        'CORTE':    [         20,     30,     41,      42],
        'CODIGO_BOBINA': [ 'COD_2', 'COD_3', 'COD_4', 'COD_4']
    })

    new = pd.DataFrame({
        'TAG_CABO': ['TAG1', 'TAG2', 'TAG3', 'TAG4.1', 'NEW'],
        'CORTE':    [10,       200,    30,     41,      50]
    })

    old_sorted = old.sort_values(by='TAG_CABO')
    new_sorted = new.sort_values(by='TAG_CABO')

    igual_tag_for_compare_corte = old_sorted.merge(new_sorted, on='TAG_CABO', how='inner', suffixes=('_OLD', '_NEW'))

    novas_linhas = new.merge(old['TAG_CABO'], how='left', on=['TAG_CABO'], indicator=True)
    novas_linhas = novas_linhas[novas_linhas['_merge'] == 'left_only'].drop(columns=['_merge'])
    print()

except Exception as e:
    print(e)

