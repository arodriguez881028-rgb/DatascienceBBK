# -*- coding: utf-8 -*-
"""
plot_brecha_ideologia.py
--------------------------------------------------------------------------------
Visualización 3: Autopercepción de Racismo vs Percepción Social por IDEOLOGÍA.
Diagrama de barras agrupadas (Azul: Autopercepción | Rojo: Sociedad).
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.viz.shared_viz import load_and_prepare_data, calculate_comparative_stats, plot_grouped_perception_bars

def main():
    print("Generando visualización comparativa por AUTOUBICACIÓN IDEOLÓGICA...")
    df = load_and_prepare_data()
    stats_df = calculate_comparative_stats(df, 'ideol_grupo')
    
    order = ['Izquierda (1-4)', 'Centro (5-6)', 'Derecha (7-10)', 'No se ubica / NS-NC']
    plot_grouped_perception_bars(
        stats_df=stats_df,
        title="Autopercepción de Racismo vs. Percepción de la Sociedad por Bloque Ideológico",
        output_filename="fig_comparativa_ideologia.png",
        xlabel="Bloque Ideológico (Escala 1 a 10)",
        order=order
    )

if __name__ == "__main__":
    main()
