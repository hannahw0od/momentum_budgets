import xarray as xr
import numpy as np
import os
import glob
import metpy.calc as mpcalc
from metpy.units import units
from metpy.xarray import grid_deltas_from_dataarray

out = '/home/users/hjwood/firstrains/era5/monthly_momentum_budget'

# Collect era5 files for u, v, and w:
path = "//gws/ssde/j25a/firstrains/hwood/era5/"

u_file = os.path.join(path, "av_monthly_u.nc")
w_file = os.path.join(path, "av_monthly_w.nc")

common_kwargs = dict(
    engine="h5netcdf",
    chunks={}
)

full_u = xr.open_dataset(u_file, **common_kwargs)
full_w = xr.open_dataset(w_file, **common_kwargs)

"du/dz"

# Pressure coordinate
p = full_u.pressure_level.values.astype(float) * 100

# uw wind on pressure levels
u = full_u.u.chunk({
    "month": 1,
    "pressure_level": -1,
    "latitude": -1,
    "longitude": -1,
})

def dudp_column(u_col):
    # u_col is a 1D profile along pressure_level
    return mpcalc.first_derivative(u_col, x=p, axis=0)

# duw/dp for every month, latitude, longitude column
dudp = xr.apply_ufunc(
    dudp_column,
    u,
    input_core_dims=[["pressure_level"]],
    output_core_dims=[["pressure_level"]],
    vectorize=True,
    dask="parallelized",
    output_dtypes=[u.dtype],
    keep_attrs=True,
    dask_gufunc_kwargs={"allow_rechunk": True},
)

"omega * du/dz"

# ERA5 vertical_velocity is omega in Pa s-1 on pressure levels
omega = full_w.w.chunk({
    "month": 1,
    "pressure_level": -1,
    "latitude": -1,
    "longitude": -1,
})

# Make sure omega matches the same grid as dudp
omega = omega.broadcast_like(dudp)

# Pressure-coordinate vertical advection term
omega_dudp = omega * dudp


omega_dudp = full_w.w * dudp

# Save
omega_dudp.to_dataset(name="omega_dudp").to_netcdf(
    os.path.join(out, "omega_dudp.nc")
)