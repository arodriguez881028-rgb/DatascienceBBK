# -*- coding: utf-8 -*-
"""
plot_brecha_edad.py
--------------------------------------------------------------------------------
Visualización 4: Autopercepción de Racismo vs Percepción Social por EDAD.
Diagrama de barras agrupadas (Azul: Autopercepción | Rojo: Sociedad).
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.viz.shared_viz import load_and_prepare_data, calculate_comparative_stats, plot_grouped_perception_bars

def main():
    print("Generando visualización comparativa por TRAMO DE EDAD...")
    df = load_and_prepare_data()
    stats_df = calculate_comparative_stats(df, 'edad_grupo')
    
    order = ['18-24', '25-34', '35-49', '50-64', '65+']
    plot_grouped_perception_bars(
        stats_df=stats_df,
        title="Autopercepción de Racismo vs. Percepción de la Sociedad por Tramo de Edad",
        output_filename="fig_comparativa_edad.png",
        xlabel="Tramo de Edad",
        order=order
    )

if __name__ == "__main__":
    main()
