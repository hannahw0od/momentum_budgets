#!/bin/bash
#SBATCH --job-name=monsoon_mask
#SBATCH --output=monsoon_mask_%j.out
#SBATCH --error=monsoon_mask_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=128G
#SBATCH --time=10:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

echo "Started: $(date)"

python global_monsoon_mask.py

echo "Finished: $(date)"