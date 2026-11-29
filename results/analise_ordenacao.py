import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

sns.set_theme(style="whitegrid", palette="colorblind")
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 14
})

def carregar_dados():
    """Carrega os dados experimentais procurando em diretórios padrão."""
    caminhos = [
        'resultados_ordenacao.csv',
        '/workspace/knowledge/resultados_ordenacao.csv',
        '../resultados_ordenacao.csv'
    ]
    for caminho in caminhos:
        if os.path.exists(caminho):
            df = pd.read_csv(caminho)
            print(f"✓ Dados carregados de '{caminho}': {len(df)} medições encontradas.")
            return df
    raise FileNotFoundError("O arquivo 'resultados_ordenacao.csv' não foi encontrado nos caminhos padrão.")

def calcular_estatisticas_descritivas(df):
    """
    Calcula Média, Desvio Padrão, Erro Padrão, IC 95%, Margem de Erro Relativa (%)
    e Quantidade Ideal de Amostras (n_ideal para e=5% e IC=95%).
    """
    summary = df.groupby(['Cenario_Vetor', 'Tamanho_N', 'Algoritmo'])['Tempo_Microsegundos'].agg(
        n_amostras='count',
        media_us='mean',
        desvio_padrao='std'
    ).reset_index()

    z_95 = 1.96
    erro_relativo_alvo = 0.05

    summary['erro_padrao'] = summary['desvio_padrao'] / np.sqrt(summary['n_amostras'])
    summary['ic95_margem'] = z_95 * summary['erro_padrao']
    summary['ic95_inferior'] = summary['media_us'] - summary['ic95_margem']
    summary['ic95_superior'] = summary['media_us'] + summary['ic95_margem']
    summary['erro_relativo_pct'] = (summary['ic95_margem'] / summary['media_us']) * 100
    
    summary['n_ideal_5pct'] = ((z_95 * summary['desvio_padrao']) / (erro_relativo_alvo * summary['media_us'])) ** 2
    summary['n_ideal_5pct'] = np.ceil(summary['n_ideal_5pct']).astype(int)

    return summary

def gerar_grafico_caso_medio(summary_df):
    """Gera gráfico de desempenho com IC 95% para o Caso Médio (Vetores Aleatórios)."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    df_aleatorio = summary_df[summary_df['Cenario_Vetor'] == 'Aleatorio']
    algoritmos = df_aleatorio['Algoritmo'].unique()
    
    cores = {
        'MergeSort': '#0072B2',
        'QuickSort_Iterativo': '#009E73',
        'QuickSort_Recursivo': '#D55E00'
    }
    
    for algo in algoritmos:
        sub = df_aleatorio[df_aleatorio['Algoritmo'] == algo]
        ax.errorbar(
            sub['Tamanho_N'], 
            sub['media_us'], 
            yerr=sub['ic95_margem'],
            label=algo.replace('_', ' '),
            fmt='-o',
            capsize=4,
            capthick=1.5,
            linewidth=2,
            color=cores.get(algo, '#333333')
        )

    ax.set_title('Desempenho no Caso Médio (Vetores Aleatórios)\nTempo Médio (µs) com Intervalo de Confiança de 95%', pad=15)
    ax.set_xlabel('Tamanho da Entrada (N)')
    ax.set_ylabel('Tempo de Execução (µs)')
    ax.legend(title='Algoritmo', frameon=True)
    plt.tight_layout()
    plt.savefig('grafico_caso_medio_aleatorio.png', dpi=300)
    print("✓ Gráfico 'grafico_caso_medio_aleatorio.png' salvo com sucesso.")
    plt.close()

def gerar_grafico_pior_caso(summary_df):
    """Gera gráfico demonstrando a degradação O(N²) do QuickSort nos Piores Casos."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    df_ord = summary_df[summary_df['Cenario_Vetor'] == 'Ordenado'].pivot(index='Tamanho_N', columns='Algoritmo', values='media_us') / 1000.0
    df_inv = summary_df[summary_df['Cenario_Vetor'] == 'Inverso'].pivot(index='Tamanho_N', columns='Algoritmo', values='media_us') / 1000.0

    cores = ['#0072B2', '#009E73', '#D55E00']

    df_ord.plot(kind='bar', ax=ax1, color=cores, width=0.8)
    ax1.set_title('Vetor Já Ordenado')
    ax1.set_xlabel('Tamanho (N)')
    ax1.set_ylabel('Tempo de Execução (ms)')
    ax1.tick_params(axis='x', rotation=0)

    df_inv.plot(kind='bar', ax=ax2, color=cores, width=0.8)
    ax2.set_title('Vetor Inversamente Ordenado (Pior Caso)')
    ax2.set_xlabel('Tamanho (N)')
    ax2.set_ylabel('Tempo de Execução (ms)')
    ax2.tick_params(axis='x', rotation=0)

    fig.suptitle('Degradação O(N²) do QuickSort em Entradas Ordenadas vs MergeSort O(N log N)', fontsize=14, y=0.98)

    plt.tight_layout(rect=[0, 0, 1, 0.92])

    plt.savefig('grafico_pior_caso_degradacao.png', dpi=300, bbox_inches='tight')
    print("✓ Gráfico 'grafico_pior_caso_degradacao.png' salvo com sucesso.")
    plt.close()

def executar_anova_e_tukey(df, cenario='Aleatorio', tamanho_n=50000):
    """Realiza teste ANOVA de uma via e Teste Posterior de Tukey (Tukey HSD)."""
    sub_df = df[(df['Cenario_Vetor'] == cenario) & (df['Tamanho_N'] == tamanho_n)]
    
    grupos = [grupo['Tempo_Microsegundos'].values for _, grupo in sub_df.groupby('Algoritmo')]
    nomes_grupos = list(sub_df['Algoritmo'].unique())

    print(f"\n========================================================")
    print(f"  ANÁLISE ESTATÍSTICA (ANOVA + TUKEY) - N={tamanho_n} | {cenario}")
    print(f"========================================================")
    
    f_stat, p_val = stats.f_oneway(*grupos)
    print(f"F-Estatística: {f_stat:.4f} | p-valor: {p_val:.4e}")
    if p_val < 0.05:
        print("-> Conclusão ANOVA: Há diferença estatisticamente significativa entre pelo menos dois algoritmos (p < 0,05).")
    else:
        print("-> Conclusão ANOVA: Não há diferença estatisticamente significativa (p >= 0,05).")

    tukey = pairwise_tukeyhsd(endog=sub_df['Tempo_Microsegundos'], groups=sub_df['Algoritmo'], alpha=0.05)
    print("\n--- Teste HSD de Tukey (Comparações Par a Par) ---")
    print(tukey)

def main():
    df = carregar_dados()
    summary = calcular_estatisticas_descritivas(df)
    
    summary.to_csv('tabela_resumo_estatistico.csv', index=False)
    print("✓ Tabela de resumo exportada para 'tabela_resumo_estatistico.csv'.")
    
    print("\n--- Amostra do Resumo Estatístico (N=50000, Aleatório) ---")
    print(summary[(summary['Tamanho_N'] == 50000) & (summary['Cenario_Vetor'] == 'Aleatorio')][['Algoritmo', 'media_us', 'desvio_padrao', 'erro_relativo_pct', 'n_ideal_5pct']])

    gerar_grafico_caso_medio(summary)
    gerar_grafico_pior_caso(summary)

    executar_anova_e_tukey(df, cenario='Aleatorio', tamanho_n=50000)

if __name__ == '__main__':
    main()
