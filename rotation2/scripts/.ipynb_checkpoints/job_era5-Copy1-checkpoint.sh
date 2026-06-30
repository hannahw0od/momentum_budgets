#!/bin/bash
#SBATCH --job-name=geopotential
#SBATCH --output=geo.out
#SBATCH --error=geo.err
#SBATCH --cpus-per-task=6
#SBATCH --mem=256G
#SBATCH --time=15:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python monthly_geopot_era5.py