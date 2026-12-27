exec(open('compare.py').read().split('os.chdir')[0])
for m in ('Al_ROKS_OT','NiO_LOWDIN','NiO_TENSORIAL','H2_USPP'):
    for v in ('default','one_group'): print(f'{m}_{v}',compare(load(f'edge/{m}_{v}'),load(f'edge/{m}_full_grid')))
