#!/bin/bash
# ten runs of MoS2/default with each version, one pair at a time, every run on four idle cores of its own
D=$(cd "$(dirname "$0")"; pwd); . $D/env.sh > /dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm; L=$LD_LIBRARY_PATH
idle(){ a=$(grep '^cpu[0-9]' /proc/stat); sleep 1; paste <(echo "$a") <(grep '^cpu[0-9]' /proc/stat) | awk '{n=(NF/2); print $(n+5)-$5, substr($1,4)}' | sort -rn | awk '$2<64{print $2}' | head -8; }
one(){ R=$D/../runtime_$1; w=$D/times/$1_$2; mkdir -p $w; cd $w; cp $D/after/MoS2/default/a.inp .; s=$(date +%s.%N)
 CP2K_DATA_DIR=$R/data LD_LIBRARY_PATH=$R:$L taskset -c $3 /usr/bin/time -f "%M" -o mem.txt mpirun --bind-to none -n 4 $R/cp2k.psmp a.inp > a.out 2>&1 < /dev/null; echo "$(date +%s.%N) - $s" | bc > t.txt; }
rm -rf $D/times
for i in 1 2 3 4 5 6 7 8 9 10; do c=($(idle)); one master $i $(IFS=,; echo "${c[*]:0:4}") & one fix $i $(IFS=,; echo "${c[*]:4:4}") & wait; done
for t in master fix; do echo $t $(cat $D/times/${t}_*/t.txt | sort -n); done; echo TIMES_DONE
