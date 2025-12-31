#!/bin/bash
#PBS -N parallel_array_job
#PBS -q parallel
#PBS -l walltime=01:00:00
#PBS -l select=1:ncpus=12:mem=2GB
#PBS -J __JOB_RANGE__

cd ./CQS_4_qubit

source activate newenv

job_id=${PBS_ARRAY_INDEX}

exec > output_logs/newest_ls_job_${job_id}.out 2>error_logs/newest_ls_job_${job_id}.err

echo "Running job for Job ID: $job_id"

python 4q_func_in_all_for_HPC_new.py $job_id

echo "Job ID $job_id completed!"

