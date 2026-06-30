#!/bin/bash
#SBATCH --job-name=imerg
#SBATCH --output=imerg_%A_%a.out
#SBATCH --error=imerg_%A_%a.err
#SBATCH --time=20:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask
#SBATCH --array=0-18

set -euo pipefail

module load jaspy

export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

years=(2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024)
year=${years[$SLURM_ARRAY_TASK_ID]}

echo "Started: $(date)"
echo "Running year: $year"

python monthly_rainfall.py "$year"

echo "Finished: $(date)"