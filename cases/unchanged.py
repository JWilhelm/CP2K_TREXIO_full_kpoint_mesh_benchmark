import h5py, numpy as np
def load(d):
    with h5py.File(f'{d}/a-TREXIO.h5') as f:
        k = f['pbc/pbc_k_point'][:].reshape(-1, 3); w = f['pbc/pbc_k_point_weight'][:]
        n = f['mo']['mo_energy'].shape[0]; m = f['mo']
        c = m['mo_coefficient'][:].reshape(n, -1) + 1j*m['mo_coefficient_im'][:].reshape(n, -1)
        return dict(k=k, w=w, e=m['mo_energy'][:], o=m['mo_occupation'][:], s=m['mo_spin'][:], ik=m['mo_k_point'][:], c=c)
def compare(a, b):
    """largest differences: k-points, weights, energies (meV), occupations, projectors"""
    if len(a['w']) != len(b['w']): return None
    dw = de = do = dp = 0.0; base = min(a['ik']), min(b['ik'])
    for i, k in enumerate(a['k']):
        d = b['k'] - k; j = np.where(np.abs(d - np.round(d)).max(1) < 1e-8)[0]
        if len(j) != 1: return f'k-point {k} found {len(j)} times'
        j = j[0]; dw = max(dw, abs(a['w'][i] - b['w'][j]))
        for s in np.unique(a['s']):
            x = np.where((a['ik'] == i + base[0]) & (a['s'] == s))[0]; y = np.where((b['ik'] == j + base[1]) & (b['s'] == s))[0]
            ea, eb = a['e'][x], b['e'][y]; de = max(de, np.abs(ea - eb).max()); do = max(do, np.abs(a['o'][x] - b['o'][y]).max())
            cut = np.where(np.diff(eb) > 1e-5)[0] + 1; g = np.split(np.arange(len(x)), cut)[:-1]   # last group may be cut off
            for q in g:
                pa = a['c'][x[q]].T @ a['c'][x[q]].conj(); pb = b['c'][y[q]].T @ b['c'][y[q]].conj(); dp = max(dp, np.abs(pa - pb).max())
    return f'd_weight {dw:.1e}  d_energy {de*27211.386:.1e} meV  d_occ {do:.1e}  d_projector {dp:.1e}'
for n in ("diamond/general","diamond/real","diamond/gamma","diamond/no_keyword","diamond/full_grid","diamond/centered_full_grid","diamond/macdonald_full_grid","diamond/symmetry_T","diamond/inversion_only","MoS2/full_grid","Fe/full_grid"):
    try: a, b = load("before/"+n), load("after/"+n); print(f"{n:30s} nk {len(a[chr(119)])} {len(b[chr(119)])}", compare(a, b))
    except Exception as x: print(n, x)
