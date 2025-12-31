#!/bin/bash
#PBS -N parallel_array_job
#PBS -q parallel
#PBS -l walltime=00:30:00
#PBS -l select=1:ncpus=12:mem=2GB
#PBS -J 0-9

cd ./CQS_3_qubit

source activate newenv

job_id=$PBS_ARRAY_INDEX

exec > output_logs/job_new_${job_id}.out 2> error_logs/job_new_${job_id}.err

echo "Running job for Job ID: $job_id"

python func_in_all_hpc.py $job_id

echo "Job for Job ID $job_id completed!"
