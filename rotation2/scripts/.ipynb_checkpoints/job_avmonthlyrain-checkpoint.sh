#!/bin/bash
#SBATCH --job-name=monthly_rain
#SBATCH --output=rain.out
#SBATCH --error=rain.err
#SBATCH --cpus-per-task=5
#SBATCH --mem=128G
#SBATCH --time=1:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python average_monthly_rain.py