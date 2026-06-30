import xarray as xr
import os
import glob

path = "/gws/ssde/j25a/firstrains/hwood/era5/"

# Monthly climatology
av_u = xr.open_dataset(
    os.path.join(path, "av_monthly_u.nc"),
    engine="h5netcdf",
)

# Yearly ERA5 files
files_u = sorted(
    glob.glob(os.path.join(path, "*_u_component_of_wind_*"))
)

# Open all yearly files lazily with dask
ds_u = xr.open_mfdataset(
    files_u,
    engine="h5netcdf",
    combine="nested",
    concat_dim="valid_time",
    coords="minimal",
    data_vars="minimal",
    compat="override",
    parallel=True,
    chunks={"valid_time":12},
)

# Month index
month = ds_u["valid_time"].dt.month

# Monthly anomalies
u_prime = ds_u["u"] - av_u["u"].sel(month=month)

# Square anomalies
u_prime_sq = u_prime ** 2

# Monthly mean of squared anomalies
u_sq_month = (
    u_prime_sq
    .groupby("valid_time.month")
    .mean("valid_time")
)

# Save result
out = u_sq_month.to_dataset(name="u_sq_prime")

out.to_netcdf(
    os.path.join(path, "av_u_sq_prime.nc"),
    compute=True,
)