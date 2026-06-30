#!/bin/bash
#SBATCH --job-name=regional_pbudget
#SBATCH --output=pbudget.out
#SBATCH --error=pbudget.err
#SBATCH --cpus-per-task=4
#SBATCH --mem=128G
#SBATCH --time=2:00:00
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

set -euo pipefail

module load jaspy

python av_pbudget_terms.py