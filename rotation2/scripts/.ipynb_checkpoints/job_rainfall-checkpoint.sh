#!/bin/bash
#SBATCH --job-name=imerg
#SBATCH --output=imerg_%A_%a.out
#SBATCH --error=imerg_%A_%a.err
#SBATCH --time=10:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask
#SBATCH --array=0-1

set -euo pipefail

module load jaspy

export OMP_NUM_THREADS=1

years=(2022 2023)
year=${years[$SLURM_ARRAY_TASK_ID]}

echo "Started: $(date)"
echo "Running year: $year"

python monthly_rainfall.py "$year"

echo "Finished: $(date)"