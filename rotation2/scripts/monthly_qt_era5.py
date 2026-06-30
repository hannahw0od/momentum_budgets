import xarray as xr
import os
import glob
from multiprocessing import Pool

''' Calculate the average monthly q, t across years
2000 - 2025 from era5 monthly mean data '''


path = "//gws/ssde/j25a/firstrains/hwood/era5/"

def process_variable(pattern, out_name):
    files = glob.glob(os.path.join(path, pattern))

    ds = xr.open_mfdataset(
        files,
        engine="h5netcdf",
        chunks={"valid_time": 12},
        combine="by_coords",
        parallel=True,
    )

    monthly = ds.groupby("valid_time.month").mean("valid_time")
    monthly.to_netcdf(os.path.join(path, out_name))

if __name__ == "__main__":
    jobs = [
        ("*_specific_humidity_*", "av_monthly_q.nc"),
        ("*_temperature_*", "av_monthly_t.nc"),
    ]

    with Pool(processes=2) as pool:
        pool.starmap(process_variable, jobs)
