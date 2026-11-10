# -*- coding: utf-8 -*-
"""
shared_viz.py
--------------------------------------------------------------------------------
Módulo compartido para la preparación de datos y renderizado de gráficos de barras
agrupadas comparativas (Autopercepción P12_1 vs Percepción Social P12_2).
CIS Estudio 3536 (Diciembre 2025).
--------------------------------------------------------------------------------
"""

import zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.stats.weightstats import DescrStatsW

# Rutas estándar
BASE_DIR = Path("/Users/alejandrorodriguezpena/DatascienceBBK")
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

ZIP_PATH = Path("/Users/alejandrorodriguezpena/Downloads/MD3536.zip")
CSV_INTERNAL = "3536_num.csv"

# Paleta estandarizada
COLOR_AUTO = "#2b5c8f"     # Azul: Autopercepción de racismo (P12_1)
COLOR_SOCIEDAD = "#d95f02" # Rojo / Naranja intenso: Percepción de racismo social (P12_2)


def add_cis_caption(ax, base_desc: str, n_unweighted: int, additional_notes: str = None):
    """Inserta el pie metodológico estandarizado obligatorio en cada visualización."""
    caption = f"Fuente: CIS, Barómetro de diciembre de 2025 (Estudio 3536) | Base: {base_desc}, n = {n_unweighted:,}"
    if additional_notes:
        caption += f" ({additional_notes})"
    caption += " | Estimaciones ponderadas (PESO)"
    
    ax.annotate(
        caption,
        xy=(0.5, -0.16),
        xycoords='axes fraction',
        ha='center',
        va='top',
        fontsize=8.5,
        color='#444444',
        style='italic'
    )


def load_and_prepare_data() -> pd.DataFrame:
    """Carga los microdatos oficiales del CIS 3536 y aplica las recodificaciones maestras."""
    if not ZIP_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo de microdatos en {ZIP_PATH}")

    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        with z.open(CSV_INTERNAL) as f:
            df_raw = pd.read_csv(f, sep=';', decimal=',', low_memory=False)

    cols_maestras = [
        'REGISTRO', 'PESO', 'EDAD', 'SEXO', 'ESCIDEOL', 'ESTUDIOS',
        'INGRESHOG', 'PAISNAC', 'P10', 'P11', 'P12_1', 'P12_2'
    ]
    df = df_raw[cols_maestras].copy()

    # Tipos numéricos
    df['PESO'] = pd.to_numeric(df['PESO'], errors='coerce')
    df['EDAD'] = pd.to_numeric(df['EDAD'], errors='coerce')

    # Escalas P12 (98 y 99 son NS/NC -> NaN)
    df['p12_1_clean'] = df['P12_1'].replace([98, 99], np.nan).astype(float)
    df['p12_2_clean'] = df['P12_2'].replace([98, 99], np.nan).astype(float)
    df['brecha'] = df['p12_2_clean'] - df['p12_1_clean']

    # 1. Sexo
    df['sexo_label'] = df['SEXO'].map({1: 'Hombre', 2: 'Mujer'})

    # 2. Ingresos del Hogar (3 tramos solicitados)
    def agrupar_ingresos(val):
        if pd.isna(val) or val in [8, 9, 98, 99]:
            return np.nan
        if val in [5, 6]:
            return '1. Bajos (≤1.800€)'
        elif val in [3, 4]:
            return '2. Medios (1.801-3.900€)'
        elif val in [1, 2]:
            return '3. Altos (>3.900€)'
        return np.nan
    df['ingreso_grupo'] = df['INGRESHOG'].apply(agrupar_ingresos)

    # 3. Ideología (4 bloques)
    def agrupar_ideol(val):
        if 1 <= val <= 4:
            return 'Izquierda (1-4)'
        elif 5 <= val <= 6:
            return 'Centro (5-6)'
        elif 7 <= val <= 10:
            return 'Derecha (7-10)'
        elif val in [98, 99]:
            return 'No se ubica / NS-NC'
        return np.nan
    df['ideol_grupo'] = df['ESCIDEOL'].apply(agrupar_ideol)

    # 4. Edad (5 tramos sociológicos)
    bins_edad = [17, 24, 34, 49, 64, 120]
    labels_edad = ['18-24', '25-34', '35-49', '50-64', '65+']
    df['edad_grupo'] = pd.cut(df['EDAD'], bins=bins_edad, labels=labels_edad)

    # 5. Educación (4 niveles formativos consolidados)
    def agrupar_estudios(val):
        if val in [1, 2]:
            return '1. Primaria o menos'
        elif val in [3, 4]:
            return '2. Secundaria'
        elif val == 5:
            return '3. F.P.'
        elif val == 6:
            return '4. Superiores / Universidad'
        return np.nan
    df['edu_grupo'] = df['ESTUDIOS'].apply(agrupar_estudios)

    return df


def calculate_comparative_stats(df: pd.DataFrame, group_col: str, min_n: int = 30) -> pd.DataFrame:
    """
    Calcula las medias ponderadas y errores estándar de P12_1 y P12_2 por cada categoría.
    Aplica la regla de corte n < 30.
    """
    filas = []
    for val, grp in df.groupby(group_col, observed=False):
        n_unw = grp['brecha'].notna().sum()
        if n_unw < min_n:
            continue
        
        # P12_1 (Autopercepción)
        s1 = grp['p12_1_clean'].dropna()
        w1 = grp.loc[s1.index, 'PESO']
        dsw1 = DescrStatsW(s1, weights=w1, ddof=1)

        # P12_2 (Percepción Social)
        s2 = grp['p12_2_clean'].dropna()
        w2 = grp.loc[s2.index, 'PESO']
        dsw2 = DescrStatsW(s2, weights=w2, ddof=1)

        # Brecha
        sb = grp['brecha'].dropna()
        wb = grp.loc[sb.index, 'PESO']
        dswb = DescrStatsW(sb, weights=wb, ddof=1)

        filas.append({
            'categoria': str(val),
            'n_unweighted': n_unw,
            'p12_1_mean': dsw1.mean,
            'p12_1_se': dsw1.std_mean,
            'p12_2_mean': dsw2.mean,
            'p12_2_se': dsw2.std_mean,
            'brecha_mean': dswb.mean,
            'brecha_se': dswb.std_mean
        })

    return pd.DataFrame(filas)


def plot_grouped_perception_bars(
    stats_df: pd.DataFrame,
    title: str,
    output_filename: str,
    xlabel: str = "Categoría",
    order: list = None
):
    """
    Genera un diagrama de barras agrupadas donde cada categoría tiene 2 barras juntas:
    - Barra 1 (Azul): Autopercepción de racismo (P12_1)
    - Barra 2 (Rojo): Percepción de racismo en la sociedad (P12_2)
    Incluye IC al 95%, etiquetas de valor y escala completa 0 a 10.
    """
    df_plot = stats_df.copy()
    if order is not None:
        df_plot['sort_key'] = df_plot['categoria'].map({k: i for i, k in enumerate(order)})
        df_plot = df_plot.dropna(subset=['sort_key']).sort_values('sort_key').reset_index(drop=True)

    n_groups = len(df_plot)
    indices = np.arange(n_groups)
    bar_width = 0.32

    fig, ax = plt.subplots(figsize=(10, 6))

    # Error bars (IC 95% = 1.96 * SE)
    err1 = 1.96 * df_plot['p12_1_se']
    err2 = 1.96 * df_plot['p12_2_se']

    # Barra 1: Autopercepción (Azul)
    bars1 = ax.bar(
        indices - bar_width / 2.0,
        df_plot['p12_1_mean'],
        width=bar_width,
        yerr=err1,
        capsize=4,
        color=COLOR_AUTO,
        label='Autopercepción de racismo (¿Dónde se ubicaría Ud.?)',
        alpha=0.9,
        edgecolor='white'
    )

    # Barra 2: Sociedad (Rojo)
    bars2 = ax.bar(
        indices + bar_width / 2.0,
        df_plot['p12_2_mean'],
        width=bar_width,
        yerr=err2,
        capsize=4,
        color=COLOR_SOCIEDAD,
        label='Percepción de la sociedad (¿Dónde ubicaría a la sociedad española?)',
        alpha=0.9,
        edgecolor='white'
    )

    # Etiquetas de valor numérico encima de cada barra
    for bar in bars1:
        yval = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            yval + 0.25,
            f"{yval:.2f}",
            ha='center',
            va='bottom',
            fontsize=9.5,
            fontweight='bold',
            color=COLOR_AUTO
        )

    for bar in bars2:
        yval = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            yval + 0.25,
            f"{yval:.2f}",
            ha='center',
            va='bottom',
            fontsize=9.5,
            fontweight='bold',
            color=COLOR_SOCIEDAD
        )

    # Brecha declarada anotada arriba de cada par
    for i, row in df_plot.iterrows():
        b_val = row['brecha_mean']
        max_y = row['p12_2_mean'] + 0.95
        ax.annotate(
            f"Brecha: +{b_val:.2f}",
            xy=(indices[i], max_y),
            ha='center',
            va='bottom',
            fontsize=9,
            fontstyle='italic',
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#f8f9fa', edgecolor='#dddddd')
        )

    # Formato general de ejes y rejilla
    ax.set_title(title, fontsize=12.5, fontweight='bold', pad=18)
    ax.set_ylabel('Puntuación Media en Escala de Racismo (0=Nada, 10=Muy)', fontsize=10)
    ax.set_xlabel(xlabel, fontsize=10.5)
    ax.set_ylim(0, 10.0) # Escala completa oficial del CIS
    ax.set_yticks(range(0, 11))
    ax.set_xticks(indices)
    ax.set_xticklabels(df_plot['categoria'], fontsize=9.5)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    # Leyenda clara
    ax.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.95, fontsize=9.5)

    total_n = int(df_plot['n_unweighted'].sum())
    add_cis_caption(ax, f"Población con respuesta válida clasificada por {xlabel.lower()}", total_n)

    fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.18)
    output_path = OUTPUTS_DIR / output_filename
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[OK] Gráfica guardada: {output_path.resolve()}")
