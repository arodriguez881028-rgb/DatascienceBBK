"""Comparación reproducible de mejoras; ejecutar con el entorno py311."""
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.model_selection import GroupKFold, KFold
from sklearn.metrics import mean_absolute_error

BASE = Path(__file__).resolve().parent
OUT = BASE / 'outputs' / 'mejoras_v2'
OUT.mkdir(parents=True, exist_ok=True)
train = pd.read_csv(BASE / 'data/train.csv')
test = pd.read_csv(BASE / 'data/test.csv')
sample = pd.read_csv(BASE / 'data/sample_submission.csv')
y = train.Price_euros.to_numpy()


def features(df, improved):
    x = df.drop(columns=['id', 'Price_euros'], errors='ignore').copy()
    if improved:
        x = x.drop(columns=['laptop_ID'])
    for col, name in [('Ram', 'ram_gb'), ('Weight', 'weight_kg')]:
        x[name] = pd.to_numeric(x[col].astype(str).str.extract(r'([\d.]+)', expand=False))
    x['cpu_ghz'] = pd.to_numeric(x.Cpu.str.extract(r'([\d.]+)\s*GHz', expand=False))
    x['cpu_brand'] = x.Cpu.str.split().str[0]
    x['gpu_brand'] = x.Gpu.str.split().str[0]
    dims = x.ScreenResolution.str.extract(r'(\d{3,5})\s*[xX×]\s*(\d{3,5})').astype(float)
    x['screen_width'], x['screen_height'] = dims[0], dims[1]
    x['touchscreen'] = x.ScreenResolution.str.contains('Touchscreen', case=False).astype(int)
    x['ips'] = x.ScreenResolution.str.contains('IPS', case=False).astype(int)
    x['ppi'] = np.hypot(dims[0], dims[1]) / x.Inches
    if improved:
        for col in x.select_dtypes(include=['object', 'str', 'string']).columns:
            x[col] = x[col].str.lower().str.replace(r'\s+', ' ', regex=True).str.strip()
        x['product_model'] = x.Product.str.split('(').str[0].str.strip()
        x['product_family'] = x.product_model.str.split().str[0]
        x['company_family'] = x.Company + '_' + x.product_family
        x['cpu_model'] = x.Cpu.str.replace(r'\s*[\d.]+\s*ghz', '', regex=True).str.strip()
        x['cpu_tier'] = x.Cpu.str.extract(r'(core i[3579]|core m|xeon|celeron|pentium|atom|ryzen|a[0-9]+|e-series)', expand=False).fillna('other')
        x['cpu_suffix'] = x.Cpu.str.extract(r'\d{4}([a-z]+)', expand=False).fillna('other')
        x['gpu_model'] = x.Gpu.str.replace(r'(?<=[a-z])(?=\d)', ' ', regex=True)
        x['gpu_number'] = pd.to_numeric(x.Gpu.str.extract(r'(\d{3,4})', expand=False), errors='coerce')
        x['gpu_class'] = x.Gpu.str.extract(r'(quadro|gtx|geforce|radeon|iris|hd graphics|firepro)', expand=False).fillna('other')
        for kind in ['ssd', 'hdd', 'flash storage', 'hybrid']:
            def capacity(text):
                values = re.findall(r'(\d+(?:\.\d+)?)\s*(gb|tb)\s*' + re.escape(kind), text)
                return sum(float(v) * (1000 if u == 'tb' else 1) for v, u in values)
            x['storage_' + kind.replace(' ', '_')] = x.Memory.map(capacity)
        x['pixels'] = dims[0] * dims[1]
    for c in x.select_dtypes(include=['object', 'str', 'string']).columns:
        x[c] = x[c].fillna('__missing__').astype(str)
    return x


raw_cols = [c for c in test if c not in ['id', 'laptop_ID']]
groups = pd.util.hash_pandas_object(train[raw_cols], index=False).to_numpy()
splits = list(GroupKFold(n_splits=5).split(train, y, groups))
unique = np.unique(groups)
confirm = []
for tr, va in KFold(n_splits=5, shuffle=True, random_state=123).split(unique):
    confirm.append((np.flatnonzero(np.isin(groups, unique[tr])), np.flatnonzero(np.isin(groups, unique[va]))))

configs = [
    dict(name='referencia_actual', improved=False, log=False, depth=6, loss_function='RMSE', l2_leaf_reg=5),
    dict(name='variables_rmse', improved=True, log=False, depth=6, loss_function='RMSE', l2_leaf_reg=5),
    dict(name='variables_mae', improved=True, log=False, depth=5, loss_function='MAE', l2_leaf_reg=5),
    dict(name='log_rmse_d5', improved=True, log=True, depth=5, loss_function='RMSE', l2_leaf_reg=3),
    dict(name='log_rmse_d7', improved=True, log=True, depth=7, loss_function='RMSE', l2_leaf_reg=5),
    dict(name='log_mae_d5', improved=True, log=True, depth=5, loss_function='MAE', l2_leaf_reg=3),
]


def evaluate(cfg, partitions, seed, tag):
    x = features(train, cfg['improved'])
    cats = x.select_dtypes(include=['object', 'str', 'string']).columns.tolist()
    target = np.log1p(y) if cfg['log'] else y
    oof = np.zeros(len(y))
    trees, scores = [], []
    params = {k: cfg[k] for k in ['depth', 'loss_function', 'l2_leaf_reg']}
    for fold, (tr, va) in enumerate(partitions):
        m = CatBoostRegressor(**params, iterations=3000, learning_rate=0.035,
            eval_metric='MAE', random_seed=seed + fold, thread_count=4,
            verbose=False, allow_writing_files=False)
        m.fit(x.iloc[tr], target[tr], cat_features=cats,
            eval_set=(x.iloc[va], target[va]), early_stopping_rounds=200)
        pred = m.predict(x.iloc[va])
        oof[va] = np.maximum(0, np.expm1(pred) if cfg['log'] else pred)
        trees.append(m.tree_count_)
        scores.append(mean_absolute_error(y[va], oof[va]))
    score = mean_absolute_error(y, oof)
    np.save(OUT / f'{tag}_{cfg["name"]}_oof.npy', oof)
    row = dict(modelo=cfg['name'], validacion=tag, mae=score, folds=scores, arboles=trees)
    print(json.dumps(row), flush=True)
    return row


if __name__ == '__main__':
    results = [evaluate(cfg, splits, 42, 'principal') for cfg in configs]
    ranked = sorted(results, key=lambda row: row['mae'])
    baseline = results[0]
    finalists = [row['modelo'] for row in ranked if row['modelo'] != baseline['modelo']][:2]
    confirmation = [evaluate(cfg, confirm, 123, 'confirmacion') for cfg in configs
                    if cfg['name'] in ['referencia_actual', *finalists]]
    pd.DataFrame(results + confirmation).to_csv(OUT / 'comparacion.csv', index=False)
    stable = [name for name in finalists
              if next(r for r in confirmation if r['modelo'] == name)['mae'] < confirmation[0]['mae']
              and next(r for r in results if r['modelo'] == name)['mae'] < baseline['mae']]
    if not stable:
        print('No hay mejora confirmada. Se conserva el envío anterior.', flush=True)
    else:
        best = min(stable, key=lambda name: np.mean([r['mae'] for r in results + confirmation if r['modelo'] == name]))
        cfg = next(c for c in configs if c['name'] == best)
        x, xt = features(train, cfg['improved']), features(test, cfg['improved'])
        cats = x.select_dtypes(include=['object', 'str', 'string']).columns.tolist()
        ntrees = int(np.median([v for r in results + confirmation if r['modelo'] == best for v in r['arboles']]))
        preds = []
        for seed in [42, 123, 2026]:
            m = CatBoostRegressor(**{k: cfg[k] for k in ['depth', 'loss_function', 'l2_leaf_reg']},
                iterations=ntrees, learning_rate=0.035, random_seed=seed, verbose=False,
                thread_count=4, allow_writing_files=False)
            m.fit(x, np.log1p(y) if cfg['log'] else y, cat_features=cats)
            raw = m.predict(xt)
            preds.append(np.maximum(0, np.expm1(raw) if cfg['log'] else raw))
            m.save_model(str(OUT / f'{best}_{seed}.cbm'))
        prediction = np.mean(preds, axis=0)
        submission = sample.copy()
        submission['Price_euros'] = submission.id.map(pd.Series(prediction, index=test.id))
        assert len(submission) == 391 and submission.id.equals(sample.id)
        assert np.isfinite(submission.Price_euros).all() and submission.Price_euros.ge(0).all()
        submission.to_csv(OUT / 'submission_v2.csv', index=False)
        (OUT / 'modelo_elegido.json').write_text(json.dumps(dict(config=cfg, trees=ntrees,
            seeds=[42, 123, 2026], nota='La validación compara modelos de una semilla por fold; el promedio final de semillas no se ha validado por separado.'), indent=2))
        print('GENERADO:', OUT / 'submission_v2.csv', 'modelo:', best, flush=True)
