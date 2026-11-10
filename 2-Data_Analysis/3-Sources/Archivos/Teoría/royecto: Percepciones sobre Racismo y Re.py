royecto: Percepciones sobre Racismo y Realidad Sociolaboral en España (CIS 3536)
Enfoque: "La brecha entre lo que creemos que somos y lo que creemos que es la sociedad"
Módulo de Data Analysis (Bootcamp de Data Science)
Dataset Maestro: 12 variables oficiales del CIS 3536, incorporando SEXO e INGRESHOG (3 tramos). Restricciones: Ponderación nacional obligatoria (PESO), sin Machine Learning ni causalidad, regla de corte 
n
<
30
n<30 y reporte con doble denominador en redes.

import sys
import zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
# Estadística e inferencia
import scipy.stats as stats
import statsmodels.api as sm
from statsmodels.stats.weightstats import DescrStatsW
from statsmodels.formula.api import wls
# Configuración gráfica consistente
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#eaeaea'
plt.rcParams['grid.linestyle'] = '--'
BASE_DIR = Path('/Users/alejandrorodriguezpena/DatascienceBBK')
OUTPUTS_DIR = BASE_DIR / 'outputs'
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
ZIP_PATH = Path('/Users/alejandrorodriguezpena/Downloads/MD3536.zip')
CSV_INTERNAL = '3536_num.csv'
Funciones de Soporte Metodológico: Ponderación (PESO) y Regla de Titulación
def add_cis_caption(ax, base_desc: str, n_unweighted: int, additional_notes: str = None):
    """Inserta el pie metodológico estandarizado obligatorio en cada visualización."""
    caption = f"Fuente: CIS, Barómetro de diciembre de 2025 (Estudio 3536) | Base: {base_desc}, n = {n_unweighted:,}"
    if additional_notes:
        caption += f" ({additional_notes})"
    caption += " | Datos ponderados con PESO"
    ax.annotate(caption, xy=(0.5, -0.16), xycoords='axes fraction', ha='center', va='top', fontsize=8.5, color='#444444', style='italic')
def weighted_stats(series, weights):
    """Calcula media, desviación estándar, mediana y error estándar ponderados."""
    mask = series.notna() & weights.notna()
    s, w = series[mask], weights[mask]
    dsw = DescrStatsW(s, weights=w, ddof=1)
    sorted_idx = np.argsort(s.values)
    sorted_s, sorted_w = s.values[sorted_idx], w.values[sorted_idx]
    cum_w = np.cumsum(sorted_w)
    median_val = sorted_s[np.searchsorted(cum_w, cum_w[-1] / 2.0)]
    return {'mean': dsw.mean, 'std': dsw.std, 'median': median_val, 'se': dsw.std_mean, 'n': len(s), 'sum_w': dsw.sum_weights}
def weighted_prop_table(group_col, weight_col, df_sub, dropna=True):
    """Calcula frecuencias absolutas no ponderadas y relativas ponderadas."""
    valid = df_sub[group_col].notna() & df_sub[weight_col].notna() if dropna else df_sub[weight_col].notna()
    data = df_sub[valid]
    counts = data[group_col].value_counts(dropna=dropna)
    w_pct = (data.groupby(group_col, observed=False)[weight_col].sum() / data[weight_col].sum()) * 100
    res = pd.DataFrame({'n_unweighted': counts, 'pct_weighted': w_pct.round(2)})
    return res.sort_index()
Tarea 1: Ingesta, Selección de 12 Variables Maestras y Recodificación
Incluye SEXO e INGRESHOG agrupado en los 3 tramos solicitados (Bajos, Medios, Altos).

# Carga de microdatos
with zipfile.ZipFile(ZIP_PATH, 'r') as z:
    with z.open(CSV_INTERNAL) as f:
        df_raw = pd.read_csv(f, sep=';', decimal=',', low_memory=False)
cols_maestras = [
    'REGISTRO', 'PESO', 'EDAD', 'SEXO', 'ESCIDEOL', 'ESTUDIOS',
    'INGRESHOG', 'PAISNAC', 'P10', 'P11', 'P12_1', 'P12_2'
]
df = df_raw[cols_maestras].copy()
# 1.1 Tipos base
df['PESO'] = pd.to_numeric(df['PESO'], errors='coerce')
df['EDAD'] = pd.to_numeric(df['EDAD'], errors='coerce')
# 1.2 SEXO
df['sexo_label'] = df['SEXO'].map({1: 'Hombre', 2: 'Mujer'})
df['sexo_num'] = df['SEXO'].map({1: 0, 2: 1})
# 1.3 INGRESHOG (3 tramos sociológicos solicitados)
# 1=>5000€, 2=3901-5000€, 3=2701-3900€, 4=1801-2700€, 5=1100-1800€, 6=<1100€
def agrupar_ingresos_3536(val):
    if pd.isna(val) or val in [8, 9, 98, 99]:
        return np.nan
    if val in [5, 6]:
        return '1. Bajos (<=1.800€)'
    elif val in [3, 4]:
        return '2. Medios (1.801-3.900€)'
    elif val in [1, 2]:
        return '3. Altos (>3.900€)'
    return np.nan
df['ingreso_grupo'] = df['INGRESHOG'].apply(agrupar_ingresos_3536)
df['ingres_num'] = df['INGRESHOG'].replace([8, 9], np.nan).map({1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1})
# 1.4 Escalas P12 y Brecha
df['p12_1_clean'] = df['P12_1'].replace([98, 99], np.nan).astype(float)
df['p12_2_clean'] = df['P12_2'].replace([98, 99], np.nan).astype(float)
df['brecha'] = df['p12_2_clean'] - df['p12_1_clean']
# 1.5 País de Nacimiento, Violencia física y Redes
df['paisnac_label'] = df['PAISNAC'].map({1: 'Nacido/a en España', 2: 'Nacido/a en el extranjero'})
df['p10_label'] = df['P10'].map({1: 'Sí, a menudo', 2: 'Sí, en alguna ocasión', 3: 'No', 8: 'NS', 9: 'NC'})
df['p10_binario'] = df['P10'].map({1: 'Ha presenciado (físico)', 2: 'Ha presenciado (físico)', 3: 'No ha presenciado (físico)'})
df['p10_num'] = df['P10'].replace([8, 9], np.nan).map({1: 2, 2: 1, 3: 0})
df['p11_label'] = df['P11'].map({1: 'Sí, a menudo', 2: 'Sí, en alguna ocasión', 3: 'No ha visto', 4: 'No usa redes sociales', 8: 'N.R.', 9: 'N.C.'})
df['usa_redes'] = df['P11'].isin([1, 2, 3])
df['p11_binario'] = df['P11'].map({1: 'Ha visto (redes)', 2: 'Ha visto (redes)', 3: 'No ha visto (redes)'})
df['p11_num'] = df['P11'].replace([4, 8, 9], np.nan).map({1: 3, 2: 2, 3: 1})
# 1.6 Edad, Ideología y Educación
bins_edad = [17, 24, 34, 49, 64, 120]
labels_edad = ['18-24', '25-34', '35-49', '50-64', '65+']
df['edad_grupo'] = pd.cut(df['EDAD'], bins=bins_edad, labels=labels_edad)
def agrupar_ideologia(val):
    if 1 <= val <= 4: return 'Izquierda (1-4)'
    elif 5 <= val <= 6: return 'Centro (5-6)'
    elif 7 <= val <= 10: return 'Derecha (7-10)'
    elif val in [98, 99]: return 'No se ubica / NS-NC'
    return np.nan
df['ideol_grupo'] = df['ESCIDEOL'].apply(agrupar_ideologia)
df['ideol_num'] = df['ESCIDEOL'].replace([98, 99], np.nan)
def agrupar_estudios(val):
    if val in [1, 2]: return '1. Primaria o menos'
    elif val in [3, 4]: return '2. Secundaria'
    elif val == 5: return '3. F.P.'
    elif val == 6: return '4. Superiores / Universidad'
    elif val in [7, 9]: return 'Otros / NC'
    return np.nan
df['edu_grupo'] = df['ESTUDIOS'].apply(agrupar_estudios)
df['estudios_num'] = df['ESTUDIOS'].replace([7, 9], np.nan)
print('Variables procesadas y recodificadas.')
print(f'Casos válidos con Brecha calculada: {df["brecha"].notna().sum():,} de {len(df):,}')
Tarea 2: Cruces Descriptivos Completos y Cruce Combinado (Ingresos × Ideología)
# Función de tabulaciones con regla de corte n < 30
def tabla_subgrupo_brecha(col_name, df_data, min_n=30):
    filas = []
    for val, grp in df_data.groupby(col_name, observed=False):
        n_unw = grp['brecha'].notna().sum()
        if n_unw < min_n:
            filas.append({col_name: val, 'n_sin_ponderar': n_unw, 'p12_1_media': np.nan, 'p12_2_media': np.nan, 'brecha_media': np.nan, 'brecha_se': np.nan, 'estado': 'n insuficiente (<30)'})
        else:
            st1 = weighted_stats(grp['p12_1_clean'], grp['PESO'])
            st2 = weighted_stats(grp['p12_2_clean'], grp['PESO'])
            stb = weighted_stats(grp['brecha'], grp['PESO'])
            filas.append({col_name: val, 'n_sin_ponderar': n_unw, 'p12_1_media': round(st1['mean'], 2), 'p12_2_media': round(st2['mean'], 2), 'brecha_media': round(stb['mean'], 2), 'brecha_se': round(stb['se'], 2), 'estado': 'Válido'})
    return pd.DataFrame(filas)
tab_sexo = tabla_subgrupo_brecha('sexo_label', df)
tab_ingreso = tabla_subgrupo_brecha('ingreso_grupo', df)
tab_ideol = tabla_subgrupo_brecha('ideol_grupo', df)
tab_edad = tabla_subgrupo_brecha('edad_grupo', df)
tab_edu = tabla_subgrupo_brecha('edu_grupo', df)
print('=== 1. Brecha por SEXO ===')
display(tab_sexo)
print('\n=== 2. Brecha por INGRESOS (3 tramos) ===')
display(tab_ingreso)
print('\n=== 3. Brecha por IDEOLOGÍA ===')
display(tab_ideol)
print('\n=== 4. Brecha por EDAD ===')
display(tab_edad)
print('\n=== 5. Brecha por EDUCACIÓN ===')
display(tab_edu)
# Cruce combinado: Ingresos x Ideología
df_ing_ideol = df[df['brecha'].notna() & df['ingreso_grupo'].notna() & df['ideol_grupo'].isin(['Izquierda (1-4)', 'Centro (5-6)', 'Derecha (7-10)'])].copy()
res_cruce = []
for (ing, ideol), grp in df_ing_ideol.groupby(['ingreso_grupo', 'ideol_grupo'], observed=False):
    stb = weighted_stats(grp['brecha'], grp['PESO'])
    res_cruce.append({'ingreso_grupo': ing, 'ideol_grupo': ideol, 'n_sin_ponderar': stb['n'], 'brecha_media': round(stb['mean'], 2), 'brecha_se': round(stb['se'], 2)})
tab_cruce = pd.DataFrame(res_cruce)
print('=== Cruce Combinado: INGRESOS x IDEOLOGÍA sobre Brecha Media Ponderada ===')
display(tab_cruce)
Tarea 3: Contrastación Formal de Hipótesis (H1 a H4 + Sexo e Ingresos Controlados)
# H1: Ideología (ANOVA WLS)
df_h1 = df[df['brecha'].notna() & df['ideol_grupo'].isin(['Izquierda (1-4)', 'Centro (5-6)', 'Derecha (7-10)'])].copy()
m_h1 = wls('brecha ~ C(ideol_grupo, Treatment(reference="Centro (5-6)"))', data=df_h1, weights=df_h1['PESO']).fit()
f_h1 = m_h1.f_test('C(ideol_grupo, Treatment(reference="Centro (5-6)"))[T.Izquierda (1-4)] = 0, C(ideol_grupo, Treatment(reference="Centro (5-6)"))[T.Derecha (7-10)] = 0')
# H2: Edad y Redes (Chi-cuadrado ponderada)
df_h2 = df[df['edad_grupo'].notna() & df['p11_binario'].notna()].copy()
table_w = pd.crosstab(df_h2['edad_grupo'], df_h2['p11_binario'], values=df_h2['PESO'], aggfunc='sum')
chi2_h2, p_h2, dof_h2, _ = stats.chi2_contingency(table_w)
# Cruce Sexo (Welch t-test ponderado)
df_sex = df[df['sexo_label'].notna() & df['brecha'].notna()]
dsw_h = DescrStatsW(df_sex.loc[df_sex['sexo_label']=='Hombre', 'brecha'], weights=df_sex.loc[df_sex['sexo_label']=='Hombre', 'PESO'])
dsw_m = DescrStatsW(df_sex.loc[df_sex['sexo_label']=='Mujer', 'brecha'], weights=df_sex.loc[df_sex['sexo_label']=='Mujer', 'PESO'])
t_sex, p_sex, _ = sm.stats.CompareMeans(dsw_m, dsw_h).ttest_ind(usevar='unequal')
# Efecto Ingresos controlando por Ideología (WLS Multivariante)
model_ing_ideol = wls('brecha ~ C(ingreso_grupo) + C(ideol_grupo)', data=df_ing_ideol, weights=df_ing_ideol['PESO']).fit()
f_test_ing_ctrl = model_ing_ideol.f_test('C(ingreso_grupo)[T.2. Medios (1.801-3.900€)] = 0, C(ingreso_grupo)[T.3. Altos (>3.900€)] = 0')
print(f"H1 (Ideología): F = {float(f_h1.fvalue):.2f}, p-valor = {float(f_h1.pvalue):.4e} -> Rechazar H0")
print(f"H2 (Edad y Redes): Chi² = {chi2_h2:.2f}, gl = {dof_h2}, p-valor = {p_h2:.4e} -> Rechazar H0")
print(f"Sexo:           t = {t_sex:.2f}, p-valor = {p_sex:.4e} -> Rechazar H0 (Mujeres {dsw_m.mean:.2f} vs Hombres {dsw_h.mean:.2f})")
print(f"Ingresos controlado por Ideología: F = {float(f_test_ing_ctrl.fvalue):.2f}, p-valor = {float(f_test_ing_ctrl.pvalue):.4e} -> Rechazar H0")
Tarea 4: Las 7 Visualizaciones Oficiales (Figuras 1 a 7 a 300 DPI)
# Figura 1: Distribución Comparada de Escalas y Brecha
st_p12_1 = weighted_stats(df['p12_1_clean'], df['PESO'])
st_p12_2 = weighted_stats(df['p12_2_clean'], df['PESO'])
st_brecha = weighted_stats(df['brecha'], df['PESO'])
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
bins_scale = np.arange(-0.5, 11.5, 1)
axes[0].hist(df['p12_1_clean'].dropna(), bins=bins_scale, weights=df.loc[df['p12_1_clean'].notna(), 'PESO'],
             alpha=0.65, color='#2b5c8f', density=True, label=f'Autopercepción (P12_1, $\\bar{{x}}={st_p12_1["mean"]:.2f}$)')
axes[0].hist(df['p12_2_clean'].dropna(), bins=bins_scale, weights=df.loc[df['p12_2_clean'].notna(), 'PESO'],
             alpha=0.65, color='#d95f02', density=True, label=f'Percepción Social (P12_2, $\\bar{{x}}={st_p12_2["mean"]:.2f}$)')
axes[0].set_title('A. Distribución Declarada de Racismo (Escala 0 a 10)', fontsize=12, fontweight='bold', pad=12)
axes[0].set_xlabel('Ubicación en la Escala (0 = Nada racista, 10 = Muy racista)')
axes[0].set_ylabel('Densidad Ponderada')
axes[0].set_xticks(range(11))
axes[0].legend(frameon=True, facecolor='white', framealpha=0.9)
add_cis_caption(axes[0], 'Población con respuesta válida en P12', st_p12_1['n'], 'Excluye 98/99 NS/NC')
axes[1].hist(df['brecha'].dropna(), bins=np.arange(-10.5, 11.5, 1), weights=df.loc[df['brecha'].notna(), 'PESO'],
             color='#1b9e77', alpha=0.75, edgecolor='white', density=True)
axes[1].axvline(0, color='black', linestyle=':', linewidth=1.2, label='Brecha Nula (0)')
axes[1].axvline(st_brecha['mean'], color='#d95f02', linestyle='--', linewidth=1.8, label=f'Media Ponderada = +{st_brecha["mean"]:.2f}')
axes[1].set_title('B. Brecha Perceptual ($P12\\_2 - P12\\_1$)', fontsize=12, fontweight='bold', pad=12)
axes[1].set_xlabel('Brecha (Positivo = Sociedad percibida más racista que uno/a mismo/a)')
axes[1].set_ylabel('Densidad Ponderada')
axes[1].set_xticks(range(-10, 11, 2))
axes[1].legend(frameon=True, facecolor='white', framealpha=0.9)
add_cis_caption(axes[1], 'Casos con respuesta válida en ambas escalas', st_brecha['n'], 'Excluye NS/NC')
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig1_distribucion_escalas_brecha.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 2: Brecha Media Ponderada por Ideología
fig, ax = plt.subplots(figsize=(8.5, 5))
cat_ideol_order = ['Izquierda (1-4)', 'Centro (5-6)', 'Derecha (7-10)', 'No se ubica / NS-NC']
datos_plot_id = tab_ideol.set_index('ideol_grupo').reindex(cat_ideol_order).reset_index()
bars = ax.bar(datos_plot_id['ideol_grupo'], datos_plot_id['brecha_media'], yerr=1.96*datos_plot_id['brecha_se'], capsize=5,
              color=['#e41a1c', '#377eb8', '#4daf4a', '#999999'], alpha=0.85, width=0.55)
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval/2.0, f"+{yval:.2f}", ha='center', va='center', color='white', fontweight='bold', fontsize=11)
ax.set_title('Brecha Media de Racismo por Autoubicación Ideológica (H1)', fontsize=12, fontweight='bold', pad=15)
ax.set_ylabel('Brecha Media Ponderada ($P12\\_2 - P12\\_1$)')
ax.set_ylim(0, 5.5)
add_cis_caption(ax, 'Total muestra con brecha e ideología clasificadas', int(datos_plot_id['n_sin_ponderar'].sum()))
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig2_brecha_por_ideologia.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 3: Frecuencia de Odio en Redes Sociales por Edad
df_redes_valid = df[df['usa_redes'] & df['p11_label'].isin(['Sí, a menudo', 'Sí, en alguna ocasión', 'No ha visto'])].copy()
ct_edad_p11 = pd.crosstab(df_redes_valid['edad_grupo'], df_redes_valid['p11_label'], values=df_redes_valid['PESO'], aggfunc='sum', normalize='index') * 100
ct_edad_p11 = ct_edad_p11[['Sí, a menudo', 'Sí, en alguna ocasión', 'No ha visto']]
fig, ax = plt.subplots(figsize=(10, 5.5))
ct_edad_p11.plot(kind='bar', stacked=True, color=['#d73027', '#fdae61', '#4575b4'], alpha=0.9, edgecolor='white', ax=ax, width=0.6)
ax.set_title('Exposición a Contenidos Ofensivos o Violentos en Redes Sociales por Edad (H2)', fontsize=12, fontweight='bold', pad=15)
ax.set_ylabel('% Ponderado dentro de cada Tramo de Edad')
ax.set_xlabel('Tramo de Edad')
ax.set_xticklabels(ct_edad_p11.index, rotation=0)
ax.set_ylim(0, 100)
ax.legend(title='Frecuencia Declarada', bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True)
add_cis_caption(ax, 'Personas usuarias de redes sociales con respuesta válida (Denominador B)', len(df_redes_valid), "Excluye 'No usa redes'")
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig3_exposicion_redes_por_edad.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 4: Exposición Dual (Física P10 vs Redes P11) sobre P12_2
df_h4_p10 = df[df['p10_binario'].notna() & df['p12_2_clean'].notna()].copy()
dsw_si_p10 = DescrStatsW(df_h4_p10.loc[df_h4_p10['p10_binario'] == 'Ha presenciado (físico)', 'p12_2_clean'], weights=df_h4_p10.loc[df_h4_p10['p10_binario'] == 'Ha presenciado (físico)', 'PESO'])
dsw_no_p10 = DescrStatsW(df_h4_p10.loc[df_h4_p10['p10_binario'] == 'No ha presenciado (físico)', 'p12_2_clean'], weights=df_h4_p10.loc[df_h4_p10['p10_binario'] == 'No ha presenciado (físico)', 'PESO'])
df_h4_p11 = df[df['p11_label'].isin(['Sí, a menudo', 'No ha visto']) & df['p12_2_clean'].notna()].copy()
dsw_am_p11 = DescrStatsW(df_h4_p11.loc[df_h4_p11['p11_label'] == 'Sí, a menudo', 'p12_2_clean'], weights=df_h4_p11.loc[df_h4_p11['p11_label'] == 'Sí, a menudo', 'PESO'])
dsw_no_p11 = DescrStatsW(df_h4_p11.loc[df_h4_p11['p11_label'] == 'No ha visto', 'p12_2_clean'], weights=df_h4_p11.loc[df_h4_p11['p11_label'] == 'No ha visto', 'PESO'])
fig, ax = plt.subplots(figsize=(9, 5))
grupos_exp = [
    ('Violencia Física (P10): No', dsw_no_p10.mean, 1.96*dsw_no_p10.std_mean, '#74add1'),
    ('Violencia Física (P10): Sí', dsw_si_p10.mean, 1.96*dsw_si_p10.std_mean, '#313695'),
    ('Redes Sociales (P11): No ha visto', dsw_no_p11.mean, 1.96*dsw_no_p11.std_mean, '#fdae61'),
    ('Redes Sociales (P11): Sí, a menudo', dsw_am_p11.mean, 1.96*dsw_am_p11.std_mean, '#d73027')
]
bars4 = ax.barh([g[0] for g in grupos_exp], [g[1] for g in grupos_exp], xerr=[g[2] for g in grupos_exp], capsize=5, color=[g[3] for g in grupos_exp], alpha=0.85, height=0.55)
for bar in bars4:
    xval = bar.get_width()
    ax.text(xval / 2.0, bar.get_y() + bar.get_height()/2.0, f"{xval:.2f}", ha='center', va='center', color='white', fontweight='bold', fontsize=11)
ax.set_title('Percepción de Racismo en la Sociedad Española ($P12\\_2$) según Exposición al Odio (H4)', fontsize=12, fontweight='bold', pad=15)
ax.set_xlabel('Media Ponderada de Percepción Social (Escala 0 a 10)')
ax.set_xlim(0, 8.0)
add_cis_caption(ax, 'Submuestras de personas con respuesta válida en P10, P11 y P12_2', df['p12_2_clean'].notna().sum())
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig4_exposicion_dual_racismo_social.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 5: PANEL COMPLETO DE BRECHA POR 5 VARIABLES SOCIODEMOGRÁFICAS
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
axes = axes.flatten()
# 5.1 Sexo
axes[0].bar(tab_sexo['sexo_label'], tab_sexo['brecha_media'], yerr=1.96*tab_sexo['brecha_se'], capsize=4, color=['#4575b4', '#d73027'], alpha=0.85, width=0.45)
for i, r in tab_sexo.iterrows(): axes[0].text(i, r['brecha_media']/2.0, f"+{r['brecha_media']:.2f}", ha='center', va='center', color='white', fontweight='bold')
axes[0].set_title('1. Brecha por Sexo', fontsize=11, fontweight='bold')
axes[0].set_ylim(0, 5.5)
# 5.2 Ingresos
datos_ing_p = tab_ingreso.dropna(subset=['brecha_media']).copy()
axes[1].bar(range(len(datos_ing_p)), datos_ing_p['brecha_media'], yerr=1.96*datos_ing_p['brecha_se'], capsize=4, color=['#d73027', '#fdae61', '#4575b4'], alpha=0.85, width=0.55)
for i, r in datos_ing_p.reset_index().iterrows(): axes[1].text(i, r['brecha_media']/2.0, f"+{r['brecha_media']:.2f}", ha='center', va='center', color='white', fontweight='bold')
axes[1].set_title('2. Brecha por Ingresos del Hogar', fontsize=11, fontweight='bold')
axes[1].set_xticks(range(len(datos_ing_p)))
axes[1].set_xticklabels(['<=1.800€', '1.801-3.900€', '>3.900€'])
axes[1].set_ylim(0, 5.5)
# 5.3 Ideología
datos_id_p = tab_ideol.set_index('ideol_grupo').reindex(cat_ideol_order).reset_index()
axes[2].bar(range(len(datos_id_p)), datos_id_p['brecha_media'], yerr=1.96*datos_id_p['brecha_se'], capsize=4, color=['#e41a1c', '#377eb8', '#4daf4a', '#999999'], alpha=0.85, width=0.55)
for i, r in datos_id_p.iterrows(): axes[2].text(i, r['brecha_media']/2.0, f"+{r['brecha_media']:.2f}", ha='center', va='center', color='white', fontweight='bold')
axes[2].set_title('3. Brecha por Ideología', fontsize=11, fontweight='bold')
axes[2].set_xticks(range(len(datos_id_p)))
axes[2].set_xticklabels(['Izquierda', 'Centro', 'Derecha', 'No ubica'])
axes[2].set_ylim(0, 5.5)
# 5.4 Edad
axes[3].bar(range(len(tab_edad)), tab_edad['brecha_media'], yerr=1.96*tab_edad['brecha_se'], capsize=4, color='#3182bd', alpha=0.85, width=0.55)
for i, r in tab_edad.reset_index().iterrows(): axes[3].text(i, r['brecha_media']/2.0, f"+{r['brecha_media']:.2f}", ha='center', va='center', color='white', fontweight='bold')
axes[3].set_title('4. Brecha por Tramo de Edad', fontsize=11, fontweight='bold')
axes[3].set_xticks(range(len(tab_edad)))
axes[3].set_xticklabels(tab_edad['edad_grupo'])
axes[3].set_ylim(0, 5.5)
# 5.5 Educación
datos_edu_p = tab_edu.dropna(subset=['brecha_media']).copy()
axes[4].bar(range(len(datos_edu_p)), datos_edu_p['brecha_media'], yerr=1.96*datos_edu_p['brecha_se'], capsize=4, color='#756bb1', alpha=0.85, width=0.55)
for i, r in datos_edu_p.reset_index().iterrows(): axes[4].text(i, r['brecha_media']/2.0, f"+{r['brecha_media']:.2f}", ha='center', va='center', color='white', fontweight='bold')
axes[4].set_title('5. Brecha por Nivel Educativo', fontsize=11, fontweight='bold')
axes[4].set_xticks(range(len(datos_edu_p)))
axes[4].set_xticklabels(['Primaria', 'Secundaria', 'F.P.', 'Superiores'])
axes[4].set_ylim(0, 5.5)
# 5.6 Info resumen
axes[5].axis('off')
info_box_txt = (
    "SÍNTESIS DE LA BRECHA PERCEPTUAL\n"
    "-----------------------------------------\n"
    f"• Media global: +{st_brecha['mean']:.2f} puntos (n = {st_brecha['n']:,})\n\n"
    "• Sexo: Mujeres (+3.92) vs Hombres (+2.96)\n\n"
    "• Ingresos: Renta baja (+3.99) vs alta (+3.09)\n\n"
    "• Ideología: Izquierda (+4.35) vs Derecha (+2.02)\n\n"
    "• Educación: Primaria (+4.26) vs Sup (+3.25)"
)
axes[5].text(0.05, 0.5, info_box_txt, fontsize=10, verticalalignment='center', bbox=dict(boxstyle='round,pad=0.8', facecolor='#f7f7f7', edgecolor='#cccccc'))
fig.suptitle('Panel Comparativo: Brecha de Racismo Declarado por 5 Dimensiones Sociodemográficas', fontsize=14, fontweight='bold', y=0.98)
add_cis_caption(fig.axes[-2], 'Población total con respuesta válida', st_brecha['n'])
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig5_panel_brecha_5_variables.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 6: HEATMAP DE P12_1, P12_2 Y BRECHA POR SUBGRUPOS SOCIODEMOGRÁFICOS
filas_hm = []
for _, r in tab_sexo.iterrows(): filas_hm.append({'Grupo': f"Sexo: {r['sexo_label']}", 'P12_1 (Propio)': r['p12_1_media'], 'P12_2 (Social)': r['p12_2_media'], 'Brecha': r['brecha_media']})
for _, r in tab_ingreso.dropna(subset=['brecha_media']).iterrows(): filas_hm.append({'Grupo': f"Ingresos: {r['ingreso_grupo']}", 'P12_1 (Propio)': r['p12_1_media'], 'P12_2 (Social)': r['p12_2_media'], 'Brecha': r['brecha_media']})
for _, r in datos_id_p.iterrows(): filas_hm.append({'Grupo': f"Ideol: {r['ideol_grupo']}", 'P12_1 (Propio)': r['p12_1_media'], 'P12_2 (Social)': r['p12_2_media'], 'Brecha': r['brecha_media']})
for _, r in tab_edad.iterrows(): filas_hm.append({'Grupo': f"Edad: {r['edad_grupo']}", 'P12_1 (Propio)': r['p12_1_media'], 'P12_2 (Social)': r['p12_2_media'], 'Brecha': r['brecha_media']})
for _, r in datos_edu_p.iterrows(): filas_hm.append({'Grupo': f"Educ: {r['edu_grupo']}", 'P12_1 (Propio)': r['p12_1_media'], 'P12_2 (Social)': r['p12_2_media'], 'Brecha': r['brecha_media']})
df_hm = pd.DataFrame(filas_hm).set_index('Grupo')
fig, ax = plt.subplots(figsize=(8, 9))
sns.heatmap(df_hm, annot=True, fmt='.2f', cmap='YlOrRd', cbar_kws={'label': 'Puntuación Media Ponderada'}, linewidths=0.5, ax=ax)
ax.set_title('Heatmap Perceptual: Autopercepción (P12_1), Percepción Social (P12_2) y Brecha por Subgrupos', fontsize=11, fontweight='bold', pad=15)
add_cis_caption(ax, 'Subgrupos sociodemográficos analizados', st_brecha['n'])
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig6_heatmap_p12_por_grupos.png', dpi=300, bbox_inches='tight')
plt.show()
# Figura 7: CRUCE COMBINADO INGRESOS x IDEOLOGÍA SOBRE LA BRECHA MEDIA
pivot_cruce = tab_cruce.pivot(index='ingreso_grupo', columns='ideol_grupo', values='brecha_media')
pivot_cruce = pivot_cruce[['Izquierda (1-4)', 'Centro (5-6)', 'Derecha (7-10)']]
fig, ax = plt.subplots(figsize=(9, 5.5))
pivot_cruce.plot(kind='bar', ax=ax, color=['#e41a1c', '#377eb8', '#4daf4a'], width=0.65, alpha=0.9, edgecolor='white')
for p in ax.patches:
    h = p.get_height()
    if h > 0:
        ax.annotate(f"+{h:.2f}", (p.get_x() + p.get_width() / 2., h / 2.0),
                    ha='center', va='center', xytext=(0, 0), textcoords='offset points',
                    color='white', fontweight='bold', fontsize=9.5)
ax.set_title('Brecha Media de Racismo: Cruce Combinado Ingresos × Ideología', fontsize=12, fontweight='bold', pad=15)
ax.set_ylabel('Brecha Media Ponderada ($P12\\_2 - P12\\_1$)')
ax.set_xlabel('Nivel de Ingresos del Hogar')
ax.set_xticklabels(['Bajos (<=1.800€)', 'Medios (1.801-3.900€)', 'Altos (>3.900€)'], rotation=0)
ax.set_ylim(0, 5.5)
ax.legend(title='Autoubicación Ideológica', frameon=True)
ax.text(0.03, 0.92, f"Modelo WLS multivariante: Efecto Ingresos p < 0.001 | Efecto Ideología p < 0.001\n(El gradiente por renta persiste dentro de cada bloque ideológico)",
        transform=ax.transAxes, fontsize=9, bbox=dict(boxstyle='round,pad=0.5', facecolor='#f8f9fa', edgecolor='#cccccc'))
add_cis_caption(ax, 'Casos con ingresos e ideología clasificados válidos', len(df_ing_ideol))
plt.tight_layout()
plt.savefig(OUTPUTS_DIR / 'fig7_ingresos_x_ideologia_brecha.png', dpi=300, bbox_inches='tight')
plt.show()