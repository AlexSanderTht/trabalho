import pandas as pd


try:
    df = pd.DataFrame({
        'grupo': [1, 1, 2, 2, 3, 3, 3],
        'valor': [10, 20, 30, 40, 50, 60, 70]
    })

    for valor in df['grupo'].unique():
        df_parte = df[df['grupo'] == valor]
        print(f"--- DataFrame para grupo {valor} ---")
        print(df_parte)
        print()

except Exception as e:
    print(e)

