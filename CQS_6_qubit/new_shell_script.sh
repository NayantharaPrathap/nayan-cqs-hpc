#!/bin/bash
#PBS -N high_conv_6q_jobs
#PBS -q parallel
#PBS -l walltime=06:00:00
#PBS -l select=2:ncpus=12:mem=2GB
#PBS -J 0-135

cd ./CQS_6_qubit
source activate newenv

# Read job_id from the filtered list
job_id=$(sed -n "$((PBS_ARRAY_INDEX+1))p" high_conv_jobs_6q.txt)

echo "Running job_id: $job_id"

# Run your Python script with job_id
python 6q_func_in_all_for_HPC.py $job_id
