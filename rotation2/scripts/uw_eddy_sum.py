import xarray as xr
import os
import glob

path = "//gws/ssde/j25a/firstrains/hwood/era5/"

av_u = xr.open_dataset(os.path.join(path, "av_monthly_u.nc"), engine="h5netcdf")
av_w = xr.open_dataset(os.path.join(path, "av_monthly_w.nc"), engine="h5netcdf")

files_u = sorted(glob.glob(os.path.join(path, "*_u_component_of_wind_*")))
files_w = sorted(glob.glob(os.path.join(path, "*_vertical_velocity_*")))

if len(files_u) != len(files_w):
    raise ValueError("files_u and files_w must have the same length")

sum_uw = None
nfiles = 0

for f1, f2 in zip(files_u, files_w):
    ds_u = xr.open_dataset(f1, engine="h5netcdf", chunks={})
    ds_w = xr.open_dataset(f2, engine="h5netcdf", chunks={})

    month = ds_u["valid_time"].dt.month

    u_prime = ds_u["u"] - av_u["u"].sel(month=month)
    w_prime = ds_w["w"] - av_w["w"].sel(month=month)

    uw_prime = u_prime * w_prime

    # collapse valid_time -> month for this year
    uw_month = (
        uw_prime
        .assign_coords(month=("valid_time", month.data))
        .groupby("month")
        .mean("valid_time")
    )

    if sum_uw is None:
        sum_uw = uw_month
    else:
        sum_uw = sum_uw + uw_month

    nfiles += 1

    ds_u.close()
    ds_w.close()

mean_uw = sum_uw / nfiles
mean_uw.to_dataset(name="uw_prime").to_netcdf(os.path.join(path, "av_uw_prime.nc"))