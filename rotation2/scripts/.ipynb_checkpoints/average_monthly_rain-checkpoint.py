import os
import glob
import sys
import xarray as xr

''' Calculate the average monthly rainfall across years
2001 - 2024 from rainfall monthly mean data '''

output_dir = "/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall"
os.makedirs(output_dir, exist_ok=True)
out_name = "av_monthly_rainfall.nc"

path = "/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall"
pattern = "*monthly_cum_rainfall_*"

files = glob.glob(os.path.join(path, pattern))

ds = xr.open_mfdataset(
    files,
    engine="h5netcdf",
    chunks={"month": 12},
    combine="by_coords",
    parallel=True,
)

monthly = ds.mean("year")
monthly.to_netcdf(os.path.join(output_dir, out_name))