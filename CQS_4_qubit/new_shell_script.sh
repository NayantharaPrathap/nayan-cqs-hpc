#!/bin/bash
#PBS -N high_conv_4q
#PBS -q parallel
#PBS -l walltime=03:00:00
#PBS -l select=2:ncpus=12:mem=2GB
#PBS -J 0-175

cd ./CQS_4_qubit
source activate newenv

# Read job_id from the filtered list
job_id=$(sed -n "$((PBS_ARRAY_INDEX+1))p" high_conv_jobs_4q.txt)

echo "Running job_id: $job_id"

# Run your Python script with job_id
python 4q_func_in_all_for_HPC_new.py $job_id
