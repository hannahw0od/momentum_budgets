import os
import glob
import xarray as xr
import time
from dask.distributed import Client
import sys

# Start the timer for this job
start = time.time()

# Get the year from slurm
year = sys.argv[1]
print(f"Processing year: {year}")

# Define base directory
base = "/badc/gpm/data/GPM-IMERG-v7/"

# Define day-of-year ranges
djf_days = list(range(1, 60)) + list(range(335, 366))
mam_days = list(range(61,152))
jja_days = list(range(152, 243))
son_days = list(range(244,334))

djf_days = sorted(set(djf_days))
mam_days = sorted(set(mam_days))
jja_days = sorted(set(jja_days))
son_days = sorted(set(son_days))

# Collect the files for one year (2003)
def collect_files(days):

    files = []
    year_path = os.path.join(base, year)

    for doy in days:
        day_str = f"{doy:03d}"
        day_path = os.path.join(year_path, day_str)

        if not os.path.exists(day_path):
            continue

        files.extend(glob.glob(os.path.join(day_path, "*.HDF5")))

    return sorted(files)

djf_files = collect_files(djf_days)
mam_files = collect_files(mam_days)
jja_files = collect_files(jja_days)
son_files = collect_files(son_days)

# Open datasets
common_kwargs = dict(
    engine="h5netcdf",
    group="Grid",
    combine="by_coords",
)

ds_djf = xr.open_mfdataset(djf_files, **common_kwargs)
ds_mam = xr.open_mfdataset(mam_files, **common_kwargs)
ds_jja = xr.open_mfdataset(jja_files, **common_kwargs)
ds_son = xr.open_mfdataset(son_files, **common_kwargs)


# Select variable + region
precip_djf = ds_djf["precipitation"].sel(lat=slice(-40, 40))
precip_mam = ds_mam["precipitation"].sel(lat=slice(-40, 40))
precip_jja = ds_jja["precipitation"].sel(lat=slice(-40, 40))
precip_son = ds_son["precipitation"].sel(lat=slice(-40, 40))

# Compute climatological means
djf_mean = precip_djf.mean(dim="time")
mam_mean = precip_mam.mean(dim="time")
jja_mean = precip_jja.mean(dim="time")
son_mean = precip_son.mean(dim="time")

# Save outputs
djf_mean.to_netcdf(f"mean_precip_DJF_{year}.nc")
mam_mean.to_netcdf(f"mean_precip_MAM_{year}.nc")
jja_mean.to_netcdf(f"mean_precip_JJA_{year}.nc")
son_mean.to_netcdf(f"mean_precip_SON_{year}.nc")
