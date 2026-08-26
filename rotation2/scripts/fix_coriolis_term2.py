import xarray as xr
import os
import numpy as np

out = "/home/users/hjwood/firstrains/era5/monthly_pbudget/"

path = "//gws/ssde/j25a/firstrains/hwood/era5/monthly_pbudget/"
ct2_file = os.path.join(path, "coriolis_t2.nc")

path_new = "/home/users/hjwood/firstrains/era5/average_monthly_terms"
temp_file = os.path.join(path_new, "av_monthly_t.nc")

common_kwargs = dict(
    engine="h5netcdf",
    chunks={}
)

ct2_ds = xr.open_dataset(ct2_file, **common_kwargs)
temp_ds = xr.open_dataset(temp_file, **common_kwargs)

ct2 = ct2_ds["coriolis_t2"].chunk({
    "month": 1,
    "pressure_level": -1,
    "latitude": -1,
    "longitude": -1,
})

T = temp_ds["t"].chunk({
    "month": 1,
    "pressure_level": -1,
    "latitude": -1,
    "longitude": -1,
})

# Pressure in Pa if pressure_level is stored in hPa
p = ct2["pressure_level"] * 100.0

ct2_new = ct2 * T * 287.0 / (9.81 * p)

ct2_new.to_dataset(name="ct2_new").to_netcdf(
    os.path.join(out, "ct2_neww.nc")
)