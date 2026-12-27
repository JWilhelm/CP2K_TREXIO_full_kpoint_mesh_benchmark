"""data of the figure from the TREXIO files -> figure_data.json"""
import h5py, json, re, glob
out = {}; H = 27.211386
for name, d in (('before', 'before/MoS2/default'), ('after', 'after/MoS2/default'), ('reference', 'after/MoS2/full_grid')):
    with h5py.File(f'{d}/a-TREXIO.h5') as f:
        k = f['pbc/pbc_k_point'][:].reshape(-1, 3); e = f['mo/mo_energy'][:].reshape(len(k), -1); o = f['mo/mo_occupation'][:].reshape(len(k), -1)
        out[name] = dict(k=k.tolist(), e=[float(x[y > 1].max()*H) for x, y in zip(e, o)])
mu = float(re.findall(r'Fermi energy:\s+(\S+)', open('after/Fe/full_grid/a.out').read())[-1])
for name, d in (('Fe_before', 'before/Fe/symmetry_T'), ('Fe_after', 'after/Fe/symmetry_T'), ('Fe_reference', 'after/Fe/full_grid')):
    with h5py.File(f'{d}/a-TREXIO.h5') as f:
        out[name] = dict(e=((f['mo/mo_energy'][:] - mu)*H).tolist(), o=f['mo/mo_occupation'][:].tolist(), spin=f['mo/mo_spin'][:].tolist())
for t in ('master', 'fix'): out['time_'+t] = sorted(float(open(x).read()) for x in glob.glob(f'times/{t}_*/t.txt'))
json.dump(out, open('figure_data.json', 'w'))
for n in ('Fe_before', 'Fe_after', 'Fe_reference'):
    w = out[n]; print(n, [round(sum(o for o, s in zip(w['o'], w['spin']) if s == i)/27, 4) for i in (0, 1)])
print(out['time_master'], out['time_fix'])
