#!/bin/bash
# run.sh <before|after> <runtime folder> <ranks>: all inputs at the same time
. $(cd "$(dirname "$0")"; pwd)/env.sh > /dev/null 2>&1
D=$(cd "$(dirname "$0")"; pwd); R=$2; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm
export CP2K_DATA_DIR=$R/data LD_LIBRARY_PATH=$R:$LD_LIBRARY_PATH
mkdir -p $D/$1; cd $D/$1; $D/py $D/make_inputs.py
for i in */*/a.inp; do ( cd $(dirname $i); rm -f *.h5
 s=$(date +%s.%N); nice -n 10 timeout 1500 mpirun --bind-to none -n $3 $R/cp2k.psmp a.inp > a.out 2>&1 < /dev/null; echo "exit $? seconds $(echo "$(date +%s.%N) - $s" | bc)" > exit.txt ) & done; wait; echo ALL_DONE
