"""Inputs for the TREXIO export of k-points: material x k-point settings."""
import os
MAT = {
 'MoS2': dict(cell='A 3.16 0 0\n B -1.58 2.7366402759588263 0\n C 0 0 20', kp='6 6 1', cut=400, added=6, uks='', smear=False,
   atoms='Mo 0.333333333333 0.666666666667 0.5\n S 0.666666666667 0.333333333333 0.578\n S 0.666666666667 0.333333333333 0.422',
   kinds=[('Mo','DZVP-MOLOPT-SR-GTH-q14','GTH-PBE-q14'),('S','DZVP-MOLOPT-SR-GTH-q6','GTH-PBE-q6')]),
 'diamond': dict(cell='A 0 1.7835 1.7835\n B 1.7835 0 1.7835\n C 1.7835 1.7835 0', kp='4 4 4', cut=300, added=4, uks='', smear=False,
   atoms='C 0 0 0\n C 0.25 0.25 0.25', kinds=[('C','DZVP-MOLOPT-SR-GTH-q4','GTH-PBE-q4')]),
 'Fe': dict(cell='A 2.87 0 0\n B 0 2.87 0\n C 0 0 2.87', kp='3 3 3', cut=500, added=12, uks='UKS\n MULTIPLICITY 5', smear=True,
   atoms='Fe 0 0 0\n Fe 0.5 0.5 0.5', kinds=[('Fe','DZVP-MOLOPT-SR-GTH-q16','GTH-PBE-q16')]),
}
def write(name, mat, kpoints, trexio):
    m = MAT[mat]; os.makedirs(name, exist_ok=True)
    smear = '&SMEAR\n METHOD FERMI_DIRAC\n ELECTRONIC_TEMPERATURE 1000\n &END' if m['smear'] else ''
    kinds = '\n'.join(f'&KIND {k}\n BASIS_SET {b}\n POTENTIAL {p}\n &END' for k, b, p in m['kinds'])
    open(f'{name}/a.inp', 'w').write(f"""&GLOBAL
 PROJECT a
 PRINT_LEVEL MEDIUM
&END GLOBAL
&FORCE_EVAL
 &DFT
 BASIS_SET_FILE_NAME BASIS_MOLOPT
 POTENTIAL_FILE_NAME GTH_POTENTIALS
 {m['uks']}
 &KPOINTS
 {kpoints}
 &END
 &MGRID
 CUTOFF {m['cut']}
 REL_CUTOFF 50
 &END
 &QS
 EPS_DEFAULT 1.0E-13
 &END
 &SCF
 EPS_SCF 1.0E-8
 MAX_SCF 80
 ADDED_MOS {m['added']}
 &MIXING
 METHOD BROYDEN_MIXING
 ALPHA 0.2
 BETA 0.5
 &END
 {smear}
 &PRINT
 &RESTART OFF
 &END
 &END
 &END
 &XC
 &XC_FUNCTIONAL PBE
 &END
 &END
 &PRINT
 &TREXIO
 {trexio}
 &END
 &END
 &END DFT
 &SUBSYS
 &CELL
 {m['cell']}
 &END
 &COORD
 SCALED
 {m['atoms']}
 &END
 {kinds}
 &END SUBSYS
&END FORCE_EVAL
""")
F = 'FULL_KPOINT_GRID T'
for mat, m in MAT.items():
    mp = f"SCHEME MONKHORST-PACK {m['kp']}"
    write(f'{mat}/full_grid', mat, mp + '\n SYMMETRY F\n FULL_GRID T', F)
    write(f'{mat}/default', mat, mp, F)
    write(f'{mat}/default_reuse_F', mat, mp, F + '\n REUSE_SCF_MOS F')
mp = 'SCHEME MONKHORST-PACK 4 4 4'
write('diamond/no_keyword', 'diamond', mp, '')
write('diamond/symmetry_T', 'diamond', mp + '\n SYMMETRY T', F)
write('diamond/symmetry_T_full_grid_T', 'diamond', mp + '\n SYMMETRY T\n FULL_GRID T', F)
write('diamond/inversion_only', 'diamond', mp + '\n SYMMETRY T\n INVERSION_SYMMETRY_ONLY T', F)
pts = [(x, y, z) for x in (-.25, .25) for y in (-.25, .25) for z in (-.25, .25)]
write('diamond/general', 'diamond', 'SCHEME GENERAL\n' + '\n'.join(f'KPOINT {x} {y} {z} 1.0' for x, y, z in pts), F)
write('diamond/real', 'diamond', 'SCHEME MONKHORST-PACK 2 2 2\n GAMMA_CENTERED T\n WAVEFUNCTIONS REAL', F)
write('diamond/gamma', 'diamond', 'SCHEME GAMMA', F)
for s, g in (('full_grid', '\n FULL_GRID T'), ('default', '')):
    write(f'diamond/macdonald_{s}', 'diamond', 'SCHEME MACDONALD 3 3 3 0.1 0.1 0.1' + g, F)
    write(f'diamond/centered_{s}', 'diamond', 'SCHEME MONKHORST-PACK 4 4 4\n GAMMA_CENTERED T' + g, F)
for mat, m in MAT.items():   # all ranks in one k-point group: the SCF orbitals can be reused
    write(f'{mat}/default_one_group', mat, f"SCHEME MONKHORST-PACK {m['kp']}\n PARALLEL_GROUP_SIZE 0", F)
write('Fe/symmetry_T', 'Fe', 'SCHEME MONKHORST-PACK 3 3 3\n SYMMETRY T', F)
