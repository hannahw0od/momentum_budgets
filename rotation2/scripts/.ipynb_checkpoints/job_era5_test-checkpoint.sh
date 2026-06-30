#!/bin/bash
#SBATCH --job-name=era5_test
#SBATCH --output=test.out
#SBATCH --error=test.err
#SBATCH --cpus-per-task=4
#SBATCH --mem=256G
#SBATCH --time=10:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python -u era5_test.py