exec(open('compare.py').read().split('os.chdir')[0])
for d in sorted(glob.glob('edge_final/*_default')+glob.glob('edge_final/*_one_group')):
    t=open(d+'/a.out',errors='replace').read(); n=os.path.basename(d); r='edge/'+n.replace('default','full_grid').replace('one_group','full_grid')
    if 'cannot recalculate the orbitals' in ' '.join(t.replace('*',' ').split()): print(n,'STOPS WITH THE MESSAGE'); continue
    try: print(n,'reused' if 'TREXIO| Reused' in t else 'diagonalised',compare(load(d),load(r)))
    except Exception as e: print(n,'NOT FINISHED',repr(e)[:60])
for n in ('Si_HF_master_symmetry_T','Si_HF_symmetry_T'):
    try: print(n,compare(load('edge/'+n),load('edge/Si_HF_full_grid')))
    except Exception as e: print(n,repr(e)[:80])
