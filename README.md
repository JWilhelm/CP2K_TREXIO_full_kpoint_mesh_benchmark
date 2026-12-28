# TREXIO export of all k-points of a mesh in CP2K: test of a bug fix

Inputs, outputs and scripts for a CP2K pull request that corrects errors of `&PRINT &TREXIO FULL_KPOINT_GRID T` and of the CASINO export:

1. Half of the k-points of a Monkhorst-Pack mesh are missing in the file with the default settings of `&KPOINTS`, and with `SYMMETRY T` together with `FULL_GRID T`.
2. The occupation numbers in the file are integers instead of the values with smearing when CP2K calculates the orbitals of the full mesh again.
3. The export overwrites the SCF orbitals, which changes the forces calculated afterwards with OT or DIIS if the SCF is not tightly converged (current CP2K master: with `SYMMETRY T`). The CASINO export has the same error.
4. For atoms outside the unit cell, the phase of the orbital coefficients is wrong with real wavefunctions and with ultrasoft pseudopotentials.

![figure](trexio_full_kpoint_grid.png)

## Content

- `cases/before`: current CP2K master of 27 December 2026 (commit 19fea699d5), `cases/after`: with the fix. Each folder has the input `a.inp`, the output `a.out` and the TREXIO file `a-TREXIO.h5`. Three MPI ranks with one thread each.
- Materials: MoS₂ monolayer (6×6 k-points, periodic in x and y), diamond (4x4x4), ferromagnetic iron with two atoms per cell (3x3x3, spin-polarized, Fermi-Dirac smearing with 1000 K).
- `cases/compare_before.txt`, `cases/compare_after.txt`: comparison of every file with the calculation of the same material with `FULL_GRID T`, where the SCF treats all k-points: number of k-points, largest differences of weights, energies, occupation numbers and orbitals. Orbitals are compared as the matrix Σ_n C_μn(k) C*_νn(k), where n runs over all orbitals with the same energy, because the phase and the choice of orbitals with equal energies are arbitrary. The highest group of energies is left out, because the export can cut through it.
- `cases/unchanged.txt`: cases where the export must stay the same, before against after.
- `methods`: further methods with the fix, each with `FULL_GRID T` (`*_full_grid`), default settings (`*_default`) and `PARALLEL_GROUP_SIZE 0` (`*_one_group`): GAPW (diamond), RI-RS Hartree-Fock (silicon), DFT+U (NiO), orbital transformation (aluminium, UKS and ROKS), ROKS (H₃ with 3×1×1 k-points, H₂⁻), hairy probes (Pt, 3×3 k-points, periodic in x and y), UPF pseudopotentials (H₂; norm-conserving and ultrasoft). `*_symmetry_T`: with crystal symmetry, atoms inside or outside the unit cell. `methods.txt`: comparison with `*_full_grid`; `d_density` is the largest difference of the density matrices of single k-points. `reused`: the export obtains the orbitals from the SCF orbitals by symmetry; `diagonalised`: it diagonalizes the Kohn-Sham matrix. The 4.3 for UKS with orbital transformation is mixing between nearly degenerate empty bands.
- `methods_without_stop`: ROKS, DFT+U with `LOWDIN` and `TENSORIAL`, and ultrasoft pseudopotentials with a first version of the fix that diagonalized the Kohn-Sham matrix for them. The energies in these files are wrong by 1 to 17 eV (`methods_without_stop.txt`), which is why the export now uses only the SCF orbitals for these methods.
- `casino_export`: diamond with a displaced atom, `SYMMETRY T`, OT with `ROTATION`, `ADDED_MOS 22`: forces with the CASINO export before and after the fix and without the export. Before the fix, one force component changes by 2.7E-5 Ha/bohr; after it, all are the same. `orbitals_symmetry_T`, `orbitals_full_grid`: the file `gwfn.data` with a symmetry-reduced and with a full SCF mesh; `compare_orbitals.py` compares them (energies agree within 3E-10 Ha, orbitals within 2E-9).
- `forces`: diamond with a displaced atom, SCF with OT, DIIS, Broyden mixing or Davidson diagonalization (`*_sym`: `SYMMETRY T`; `*_1g`: all k-points in one group of MPI ranks, so that the SCF orbitals can be reused; `*_conv`: converged SCF), and the regtest `H2-2D-debug` with the export. `fix`: with the export; `fix_off`: without `FULL_KPOINT_GRID`; `master`: current CP2K master; `ref`: `FULL_GRID T`. `forces.txt`: the forces with and without the export are the same in all 19 cases.
- `complete_mesh`: OT and real wavefunctions with `SYMMETRY T` where the SCF already has all k-points; the export diagonalizes again, because these orbitals cannot be written directly. `H3_ROKS`, `NiO_LOWDIN`: ROKS and DFT+U with `LOWDIN`, where the SCF orbitals of the complete mesh are written (`fix`); the files agree exactly with `FULL_GRID T` and `SYMMETRY F` (`ref`).
- `cases/times`: ten runs of the MoS₂ export with each version, in turn on the same machine, four MPI ranks. Ten runs of the new regtest with two ranks and two threads: 2.35 2.29 2.28 2.29 2.28 2.33 2.29 2.28 2.35 2.26 s (in the regression test run: 2.45 s).
- `cases/*.py`, `cases/*.sh`: scripts.

## Settings (all with `FULL_KPOINT_GRID T` unless stated)

| Folder | Setting |
|---|---|
| `full_grid` | `FULL_GRID T`: reference |
| `default` | default settings |
| `default_one_group` | default settings, `PARALLEL_GROUP_SIZE 0`: the SCF orbitals can be reused |
| `default_reuse_F` | default settings, `REUSE_SCF_MOS F` |
| `symmetry_T`, `symmetry_T_full_grid_T`, `inversion_only` | `SYMMETRY T`, also with `FULL_GRID T` or `INVERSION_SYMMETRY_ONLY T` |
| `centered_*`, `macdonald_*` | mesh with `GAMMA_CENTERED T`; shifted MacDonald mesh |
| `general`, `gamma`, `real` | list of k-points (`SCHEME GENERAL`), `SCHEME GAMMA`, real wavefunctions |
| `no_keyword` | without `FULL_KPOINT_GRID` |

- `real_wavefunctions`: H3 and NiO (DFT+U with `LOWDIN`) with an atom outside the unit cell, `WAVEFUNCTIONS REAL` compared with `COMPLEX`. Before the correction (`REAL/before`), the projectors on the orbitals differ by up to 1.5 (H3) and 1.7 (NiO), after it (`REAL/after`) by less than 1E-11.
