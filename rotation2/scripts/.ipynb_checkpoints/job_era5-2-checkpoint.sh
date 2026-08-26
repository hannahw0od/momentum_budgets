#!/bin/bash
#SBATCH --job-name=pressure_derivs
#SBATCH --output=duwdp.out
#SBATCH --error=duwdp.err
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --time=5:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python fix_coriolis_term2.py