#!/usr/bin/env bash
# usage (from this directory): INST=<install of the wanted build> TESTS=<its tests folder> s/run.sh s/script.py args
# builds: bede14e9 with the recording buffers rec_* for A; bede14e9 without them for today, key off; 27ee739d for today, key on, and for the build check. Paths of the original runs removed.
export TESTS PYTHONPATH=$INST:$PWD/s:$TESTS CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; exec nice python "$@"
