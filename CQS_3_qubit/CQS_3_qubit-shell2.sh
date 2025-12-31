#!/bin/bash
#PBS -N parallel_array_job
#PBS -q parallel
#PBS -l walltime=00:30:00
#PBS -l select=4:ncpus=12:mem=2GB
#PBS -J 49-95

cd ./CQS_3_qubit

source activate newenv

# Directly use PBS_ARRAY_INDEX as job_id
job_id=${PBS_ARRAY_INDEX}

# Redirect stdout and stderr to respective folders
exec > output_logs/new_ls_job_${job_id}.out 2>error_logs/new_ls_job_${job_id}.err

echo "Running job for Job ID: $job_id"

python func_in_all_for_HPC.py $job_id

echo "Job ID $job_id completed!"

