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
v_file = os.path.join(path, "av_monthly_v.nc")
w_file = os.path.join(path, "av_monthly_w.nc")
uw_file = os.path.join(path, "av_uw_prime.nc")
uv_file = os.path.join(path, "av_uv_prime.nc")

common_kwargs = dict(
    engine="h5netcdf",
    chunks={}
)

full_u = xr.open_dataset(u_file, **common_kwargs)
full_v = xr.open_dataset(v_file, **common_kwargs)
full_w = xr.open_dataset(w_file, **common_kwargs)
full_uw = xr.open_dataset(uw_file, **common_kwargs)
full_uv = xr.open_dataset(uv_file, **common_kwargs)

"du'w'/dz"

# Pressure coordinate
p = full_uw.pressure_level.values.astype(float) * 100

# uw wind on pressure levels
uw = full_uw.uw_prime.chunk({
    "month": 1,
    "pressure_level": -1,
    "latitude": -1,
    "longitude": -1,
})

def duwdp_column(uw_col):
    # uw_col is a 1D profile along pressure_level
    return mpcalc.first_derivative(uw_col, x=p, axis=0)

# duw/dp for every month, latitude, longitude column
duwdp = xr.apply_ufunc(
    duwdp_column,
    uw,
    input_core_dims=[["pressure_level"]],
    output_core_dims=[["pressure_level"]],
    vectorize=True,
    dask="parallelized",
    output_dtypes=[uw.dtype],
    keep_attrs=True,
    dask_gufunc_kwargs={"allow_rechunk": True},
)

# Save
duwdp.to_dataset(name="duwdp").to_netcdf(
    os.path.join(out, "duwdp.nc")
)