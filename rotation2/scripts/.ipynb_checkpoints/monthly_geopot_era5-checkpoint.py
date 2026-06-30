import xarray as xr
import os
import glob
from multiprocessing import Pool

''' Calculate the average monthly u, v, w across years
2000 - 2025 from era5 monthly mean data '''


path = "//gws/ssde/j25a/firstrains/hwood/era5/global_geopot_yearly/"

files = glob.glob(os.path.join(path, "*_geopotential_*"))

ds = xr.open_mfdataset(
    files,
    engine="h5netcdf",
    chunks={"valid_time": 12},
    combine="by_coords",
    parallel=True,
)

monthly = ds.groupby("valid_time.month").mean("valid_time")
monthly.to_netcdf(os.path.join(path, "av_monthly_geo.nc"))