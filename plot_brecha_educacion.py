# -*- coding: utf-8 -*-
"""
plot_brecha_educacion.py
--------------------------------------------------------------------------------
Visualización 5: Autopercepción de Racismo vs Percepción Social por NIVEL EDUCATIVO.
Diagrama de barras agrupadas (Azul: Autopercepción | Rojo: Sociedad).
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.viz.shared_viz import load_and_prepare_data, calculate_comparative_stats, plot_grouped_perception_bars

def main():
    print("Generando visualización comparativa por NIVEL EDUCATIVO...")
    df = load_and_prepare_data()
    stats_df = calculate_comparative_stats(df, 'edu_grupo')
    
    order = ['1. Primaria o menos', '2. Secundaria', '3. F.P.', '4. Superiores / Universidad']
    plot_grouped_perception_bars(
        stats_df=stats_df,
        title="Autopercepción de Racismo vs. Percepción de la Sociedad por Nivel Educativo",
        output_filename="fig_comparativa_educacion.png",
        xlabel="Nivel de Estudios",
        order=order
    )

if __name__ == "__main__":
    main()
