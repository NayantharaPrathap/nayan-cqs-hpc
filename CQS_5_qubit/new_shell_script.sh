#!/bin/bash
#PBS -N high_conv_5q_run2
#PBS -q parallel
#PBS -l walltime=03:00:00
#PBS -l select=3:ncpus=12:mem=2GB
#PBS -J 0-153

cd $PBS_O_WORKDIR
source activate newenv

# Read job_id from the filtered list
job_id=$(sed -n "$((PBS_ARRAY_INDEX+1))p" high_conv_jobs_5q.txt)

echo "Running job_id: $job_id"

# Run your Python script with job_id
python 5q_func_in_all_for_HPC.py $job_id
