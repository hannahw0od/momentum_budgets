import xarray as xr
import os
import glob

path = "//gws/ssde/j25a/firstrains/hwood/era5/"

av_u = xr.open_dataset(os.path.join(path, "av_monthly_u.nc"), engine="h5netcdf")
av_v = xr.open_dataset(os.path.join(path, "av_monthly_v.nc"), engine="h5netcdf")

files_u = sorted(glob.glob(os.path.join(path, "*_u_component_of_wind_*")))
files_v = sorted(glob.glob(os.path.join(path, "*_v_component_of_wind_*")))

if len(files_u) != len(files_v):
    raise ValueError("files_u and files_v must have the same length")

sum_uv = None
nfiles = 0

for f1, f2 in zip(files_u, files_v):
    ds_u = xr.open_dataset(f1, engine="h5netcdf", chunks={})
    ds_v = xr.open_dataset(f2, engine="h5netcdf", chunks={})

    month = ds_u["valid_time"].dt.month

    u_prime = ds_u["u"] - av_u["u"].sel(month=month)
    v_prime = ds_v["v"] - av_v["v"].sel(month=month)

    uv_prime = u_prime * v_prime

    # collapse valid_time -> month for this year
    uv_month = (
        uv_prime
        .assign_coords(month=("valid_time", month.data))
        .groupby("month")
        .mean("valid_time")
    )

    if sum_uv is None:
        sum_uv = uv_month
    else:
        sum_uv = sum_uv + uv_month

    nfiles += 1

    ds_u.close()
    ds_v.close()

mean_uv = sum_uv / nfiles
mean_uv.to_dataset(name="uv_prime").to_netcdf(os.path.join(path, "av_uv_prime.nc"))