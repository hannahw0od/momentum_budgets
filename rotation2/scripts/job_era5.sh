#!/bin/bash
#SBATCH --job-name=pressure_derivs
#SBATCH --output=dudp.out
#SBATCH --error=dudp.err
#SBATCH --cpus-per-task=2
#SBATCH --mem=128G
#SBATCH --time=5:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python dudp.py