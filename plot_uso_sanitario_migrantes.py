# -*- coding: utf-8 -*-
"""
plot_uso_sanitario_migrantes.py
--------------------------------------------------------------------------------
Módulo B: Evidencia Empírica y Desmitificación (Datos Oficiales del Estado)
Fuente: Ministerio de Sanidad (2026).
Gráfica de intervalos (rango honesto de incertidumbre):
% adicional de uso sanitario en población nacida en España vs. nacida en el extranjero.
--------------------------------------------------------------------------------
"""

from pathlib import Path
import matplotlib.pyplot as plt

# Directorio de salida
BASE_DIR = Path("/Users/alejandrorodriguezpena/DatascienceBBK")
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

# Datos oficiales desagregados (Ministerio de Sanidad, 2026)
indicadores = [
    'Visitas a Atención Primaria',
    'Consumo de medicamentos',
    'Prevalencia de enfermedades crónicas'
]
inferior = [18, 32, 24]
superior = [51, 69, 39]

# Configuración visual
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, ax = plt.subplots(figsize=(9, 4.2))

y = range(len(indicadores))
ancho_barra = [sup - inf for sup, inf in zip(superior, inferior)]

# Barras flotantes representando el intervalo
bars = ax.barh(
    y,
    ancho_barra,
    left=inferior,
    color='#2b5c8f',
    height=0.45,
    alpha=0.88,
    edgecolor='none'
)

# Etiquetas de rango al final de cada barra
for i, (inf, sup) in enumerate(zip(inferior, superior)):
    ax.text(sup + 1.2, i, f'+{inf} % a +{sup} %', va='center', fontsize=10, fontweight='bold', color='#1a365d')

# Formato de ejes y rejilla
ax.set_yticks(list(y))
ax.set_yticklabels(indicadores, fontsize=10)
ax.set_xlabel('% adicional de uso en población nacida en España vs. nacida en el extranjero', fontsize=9.5)
ax.set_xlim(0, 80)
ax.set_title('Uso Relativo del Sistema Sanitario Público: Población Autóctona vs. Migrante', fontsize=11.5, fontweight='bold', pad=15)
ax.grid(axis='x', linestyle='--', alpha=0.6)

# Pie metodológico obligatorio (Regla 4)
caption = (
    "Fuente: Ministerio de Sanidad, Informe sobre estado de salud y uso del sistema sanitario por la población migrante en España (2026)\n"
    "Base: Población nacida en España vs. nacida en el extranjero | Datos oficiales desagregados (intervalos ajustados por edad y sexo)."
)
ax.annotate(
    caption,
    xy=(0.0, -0.22),
    xycoords='axes fraction',
    ha='left',
    va='top',
    fontsize=8,
    color='#444444',
    style='italic'
)

fig.subplots_adjust(left=0.32, right=0.92, top=0.88, bottom=0.22)
output_file = OUTPUTS_DIR / "fig_uso_sanitario_migrantes.png"
plt.savefig(output_file, dpi=300)
plt.close()
print(f"[OK] Gráfica guardada exitosamente en: {output_file.resolve()}")
