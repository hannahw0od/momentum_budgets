#!/bin/bash
#SBATCH --job-name=era5_dl
#SBATCH --output=era5_%j.out
#SBATCH --error=era5_%j.err
#SBATCH --time=2:00:00
#SBATCH --mem=64G
#SBATCH --cpus-per-task=1
#SBATCH --partition=standard
#SBATCH --account=firstrains
#SBATCH --qos=dask

module load jaspy

python download_surface_geopot.py