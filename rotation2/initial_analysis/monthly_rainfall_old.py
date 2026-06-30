import os
import glob
import sys
import xarray as xr

year = int(sys.argv[1])

print(f"Processing year: {year}")

base = "/badc/gpm/data/GPM-IMERG-v7/"

def collect_files(days):
    files = []
    year_path = os.path.join(base, str(year))

    for doy in days:
        day_str = f"{doy:03d}"
        day_path = os.path.join(year_path, day_str)

        if not os.path.exists(day_path):
            continue

        files.extend(glob.glob(os.path.join(day_path, "*.HDF5")))

    return sorted(files)

months_non_leap = {
    1: range(1, 32),
    2: range(32, 60),
    3: range(60, 91),
    4: range(91, 121),
    5: range(121, 152),
    6: range(152, 182),
    7: range(182, 213),
    8: range(213, 244),
    9: range(244, 274),
    10: range(274, 305),
    11: range(305, 335),
    12: range(335, 366)
}

months_leap = {
    1: range(1, 32),
    2: range(32, 61),
    3: range(61, 92),
    4: range(92, 122),
    5: range(122, 153),
    6: range(153, 183),
    7: range(183, 214),
    8: range(214, 245),
    9: range(245, 275),
    10: range(275, 306),
    11: range(306, 336),
    12: range(336, 367)
}

leap_years = {2024, 2020, 2016, 2012, 2008, 2004, 2000}
monthly_outputs = []

for month in range(1, 13):
    if year in leap_years:
        days = months_leap[month]
    else:
        days = months_non_leap[month]

    files = collect_files(days)
    print(f"Month {month}: found {len(files)} files")

    if not files:
        continue

    ds = xr.open_mfdataset(
        files,
        engine="h5netcdf",
        group="Grid",
        combine="nested",
        concat_dim="time",
        coords="minimal",
        data_vars="minimal",
        compat="override",
        chunks={"time": 48},
        parallel=True,
    )

    ds_monthly = ds["precipitation"].sum(dim="time", skipna=True).load()
    ds.close()

    ds_monthly = ds_monthly.expand_dims(month=[month], year=[year])
    monthly_outputs.append(ds_monthly)

ds_year = xr.concat(monthly_outputs, dim="month")
ds_year.to_netcdf(f"monthly_cum_rainfall_{year}.nc")