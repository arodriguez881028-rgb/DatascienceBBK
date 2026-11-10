# -*- coding: utf-8 -*-
"""
plot_brecha_ingresos.py
--------------------------------------------------------------------------------
Visualización 2: Autopercepción de Racismo vs Percepción Social por INGRESOS DEL HOGAR.
Diagrama de barras agrupadas (Azul: Autopercepción | Rojo: Sociedad).
--------------------------------------------------------------------------------
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.viz.shared_viz import load_and_prepare_data, calculate_comparative_stats, plot_grouped_perception_bars

def main():
    print("Generando visualización comparativa por INGRESOS DEL HOGAR...")
    df = load_and_prepare_data()
    stats_df = calculate_comparative_stats(df, 'ingreso_grupo')
    
    order = ['1. Bajos (≤1.800€)', '2. Medios (1.801-3.900€)', '3. Altos (>3.900€)']
    plot_grouped_perception_bars(
        stats_df=stats_df,
        title="Autopercepción de Racismo vs. Percepción de la Sociedad por Nivel de Ingresos",
        output_filename="fig_comparativa_ingresos.png",
        xlabel="Nivel de Ingresos del Hogar",
        order=order
    )

if __name__ == "__main__":
    main()
