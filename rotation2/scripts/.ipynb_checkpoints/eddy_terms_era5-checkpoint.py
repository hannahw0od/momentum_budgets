import xarray as xr
import os
import glob
import numpy as np
import sys

path = "//gws/ssde/j25a/firstrains/hwood/era5/"

av_u = xr.open_dataset(os.path.join(path, "av_monthly_u.nc"), engine="h5netcdf")
av_v = xr.open_dataset(os.path.join(path, "av_monthly_v.nc"), engine="h5netcdf")
av_w = xr.open_dataset(os.path.join(path, "av_monthly_w.nc"), engine="h5netcdf")

def process_variable(var_name, pattern, out_name):
    files = sorted(glob.glob(os.path.join(path, pattern)))

    if var_name == "u":
        clim = av_u["u"]
    elif var_name == "v":
        clim = av_v["v"]
    elif var_name == "w":
        clim = av_w["w"]
    else:
        raise ValueError("var_name must be u, v, or w")

    monthly_sum = None

    for f in files:
        ds = xr.open_dataset(
            f,
            engine="h5netcdf",
            chunks={"valid_time": 1, "latitude": 100, "longitude": 100},
        )

        month_index = ds["valid_time"].dt.month
        anomaly = ds[var_name] - clim.sel(month=month_index)

        yearly_monthly = anomaly.groupby("valid_time.month").mean("valid_time")

        if monthly_sum is None:
            monthly_sum = yearly_monthly.copy()
        else:
            monthly_sum = monthly_sum + yearly_monthly

        ds.close()

    mean_monthly = monthly_sum / len(files)
    mean_monthly.to_netcdf(os.path.join(path, out_name))

if __name__ == "__main__":
    var = sys.argv[1]

    if var == "u":
        process_variable("u", "*_u_component_of_wind_*", "monthly_u_prime_sum.nc")
    elif var == "v":
        process_variable("v", "*_v_component_of_wind_*", "monthly_v_prime_sum.nc")
    elif var == "w":
        process_variable("w", "*_vertical_velocity_*", "monthly_w_prime_sum.nc")
    else:
        raise ValueError("Pass u, v, or w")