#!/bin/bash

# Config
start=109
end=143
batch_size=12
template="CQS_7_qubit-shell.sh"

# Loop over job_id ranges
for ((i=$start; i<=$end; i+=$batch_size)); do
    j=$((i + batch_size - 1))
    if [ $j -gt $end ]; then
        j=$end
    fi

    job_range="${i}-${j}"
    batch_script="submit_${job_range}.pbs"

    # Replace placeholder and generate a batch-specific PBS script
    sed "s/__JOB_RANGE__/$job_range/" $template > $batch_script

    # Submit the job
    qsub $batch_script
    echo "Submitted job array: $job_range"
done
