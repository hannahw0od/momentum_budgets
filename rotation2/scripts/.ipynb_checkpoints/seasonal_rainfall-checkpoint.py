import os
import glob
import xarray as xr
import sys

# Get the year and season from slurm
year = sys.argv[1]
season = sys.argv[2]
print(f"Processing year: {year}, season: {season}")

# Define base directory
base = "/badc/gpm/data/GPM-IMERG-v7/"

# Define day-of-year ranges
djf_days = list(range(1, 60)) + list(range(335, 366))
mam_days = list(range(60, 152))
jja_days = list(range(152, 244))
son_days = list(range(244, 335))

# Remove duplicates (mainly for DJF)
djf_days = sorted(set(djf_days))

season_map = {
    "DJF": djf_days,
    "MAM": mam_days,
    "JJA": jja_days,
    "SON": son_days,
}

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


days = season_map[season]
files = collect_files(days)
print(f"Found {len(files)} files")

# Open datasets
ds = xr.open_mfdataset(
    files,
    engine="h5netcdf",
    group="Grid",
    combine="by_coords",
    chunks={"time": 48},
)

precip = ds["precipitation"]
mean = precip.mean(dim="time")

mean.to_netcdf(f"mean_precip_{season}_{year}.nc")