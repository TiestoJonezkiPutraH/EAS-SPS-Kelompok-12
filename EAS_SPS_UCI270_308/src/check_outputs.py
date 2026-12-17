"""Structural and numerical verification; does not claim scientific model success."""
from pathlib import Path
import json,numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'results'
s=json.loads((R/'uci308/signal_metrics.json').read_text())
assert s['dft_max_abs_error_numpy_fft']<1e-8
assert s['lp_max_error_scipy']<1e-6 and s['hp_max_error_scipy']<1e-6
assert s['decimation_max_error_scipy']<1e-8
assert s['feature_count']==16*13
assert len(pd.read_csv(R/'uci308/features_reconstructed.csv'))==208
res=json.loads((R/'part4_results.json').read_text())
assert set(res)=={'eth-1','ace-0.3','ace-0.3-eth-0.1'}
for label,v in res.items():
    assert all(len(v[k])==16 for k in ['tau','K','ratio_measured','ratio_theory'])
    assert np.isfinite(v['ratio_measured']).all()
    assert np.min(v['tau'])>=v['tau_min']
b=json.loads((R/'uci270/bonus_metrics.json').read_text())
assert b['n_train']==1689 and b['n_heldout']==12221
p=pd.read_csv(R/'uci270/predictions_heldout.csv')
assert len(p)==12221 and p.batch.min()==3 and p.batch.max()==10
assert np.isfinite(p[['baseline_ppmv','physics_ppmv']]).all().all()
for gas in range(1,7):
    d=pd.read_csv(R/f'uci270/drift_gas{gas}.csv')
    assert len(d)==160 and np.allclose(d.loc[d.batch==1,'drift_log'],0)
for f in (ROOT/'gnuplot').glob('*.gp'):
    for ext in ['png','pdf']:
        assert (R/f'figures/{f.stem}.{ext}').stat().st_size>100
print('PASS: struktur, validasi DSP, pemisahan batch, 3 sampel P3, file grafik. Akurasi ilmiah dilaporkan terpisah.')
