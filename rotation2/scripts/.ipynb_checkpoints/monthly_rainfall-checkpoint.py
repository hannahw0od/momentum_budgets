import os
import glob
import sys
import xarray as xr

year = int(sys.argv[1])
print(f"Processing year: {year}")

output_dir = "/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall"
os.makedirs(output_dir, exist_ok=True)

base = "/badc/gpm/data/GPM-IMERG-v7/"
year_path = os.path.join(base, str(year))

months_non_leap = {
    1: range(1, 32), 2: range(32, 60), 3: range(60, 91), 4: range(91, 121),
    5: range(121, 152), 6: range(152, 182), 7: range(182, 213), 8: range(213, 244),
    9: range(244, 274), 10: range(274, 305), 11: range(305, 335), 12: range(335, 366)
}

months_leap = {
    1: range(1, 32), 2: range(32, 61), 3: range(61, 92), 4: range(92, 122),
    5: range(122, 153), 6: range(153, 183), 7: range(183, 214), 8: range(214, 245),
    9: range(245, 275), 10: range(275, 306), 11: range(306, 336), 12: range(336, 367)
}

leap_years = {2000, 2004, 2008, 2012, 2016, 2020, 2024}

def collect_files(days):
    files = []
    for doy in days:
        day_path = os.path.join(year_path, f"{doy:03d}")
        if os.path.exists(day_path):
            files.extend(glob.glob(os.path.join(day_path, "*.HDF5")))
    return sorted(files)

monthly_outputs = []

for month in range(1, 13):
    days = months_leap[month] if year in leap_years else months_non_leap[month]
    files = collect_files(days)
    print(f"Month {month}: found {len(files)} files")

    if not files:
        continue

    monthly_total = None

    for f in files:
        with xr.open_dataset(
            f,
            engine="h5netcdf",
            group="Grid",
            chunks=None,
        ) as ds:
            daily_total = ds["precipitation"].sum(dim="time", skipna=True).load() / 2

            if monthly_total is None:
                monthly_total = xr.zeros_like(daily_total)

            monthly_total = monthly_total + daily_total

    monthly_total = monthly_total.expand_dims(month=[month], year=[year])
    monthly_outputs.append(monthly_total)

ds_year = xr.concat(monthly_outputs, dim="month")
out = os.path.join(output_dir, f"monthly_cum_rainfall_{year}.nc")
ds_year.to_netcdf(out)

print(f"Wrote {out}")