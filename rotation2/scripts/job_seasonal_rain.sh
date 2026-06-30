#!/bin/bash
#SBATCH --job-name=imerg
#SBATCH --output=imerg_%A_%a.out
#SBATCH --error=imerg_%A_%a.err
#SBATCH --time=20:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask
#SBATCH --array=0-23%4

module load jaspy

years=(2000 2001 2009 2013 2015 2017)

seasons=(DJF MAM JJA SON)
year_index=$((SLURM_ARRAY_TASK_ID / 4))
season_index=$((SLURM_ARRAY_TASK_ID % 4))

year=${years[$year_index]}
season=${seasons[$season_index]}

echo "Running year: $year, season: $season"

python seasonal_rainfall.py $year $season