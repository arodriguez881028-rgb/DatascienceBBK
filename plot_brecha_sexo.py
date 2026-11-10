# -*- coding: utf-8 -*-
"""
plot_brecha_sexo.py
--------------------------------------------------------------------------------
Visualización 1: Autopercepción de Racismo vs Percepción Social por SEXO.
Diagrama de barras agrupadas (Azul: Autopercepción | Rojo: Sociedad).
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path

# Añadir raíz al sys.path para importar shared_viz
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.viz.shared_viz import load_and_prepare_data, calculate_comparative_stats, plot_grouped_perception_bars

def main():
    print("Generando visualización comparativa por SEXO...")
    df = load_and_prepare_data()
    stats_df = calculate_comparative_stats(df, 'sexo_label')
    
    order = ['Hombre', 'Mujer']
    plot_grouped_perception_bars(
        stats_df=stats_df,
        title="Autopercepción de Racismo vs. Percepción de la Sociedad por Sexo",
        output_filename="fig_comparativa_sexo.png",
        xlabel="Sexo",
        order=order
    )

if __name__ == "__main__":
    main()
