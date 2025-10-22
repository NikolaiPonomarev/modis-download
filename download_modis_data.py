import os
import planetary_computer
import pystac_client
from shapely.geometry import box
import requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed



def save_modis_item(item, out_dir):
    
    filename = item.id + ".hdf"
    out_path = os.path.join(out_dir, filename)
    
   
    href = item.assets["hdf"].href
    r = requests.get(href)
    with open(out_path, "wb") as f:
        f.write(r.content)
    print("Saved data to", out_path)
        
    return out_path


def download_modis_hdf_year(year, out_dir, min_lon, max_lon, min_lat, max_lat, max_workers=8):
    os.makedirs(out_dir, exist_ok=True)

    geom = box(min_lon, min_lat, max_lon, max_lat)

    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace,
    )

    # Search for the entire year
    date_range = f"{year}-01-01/{year}-12-31"
    search = catalog.search(
        collections=["modis-09A1-061"],
        intersects=geom,
        datetime=date_range
    )

    items = list(search.get_all_items())
    print(f"Found {len(items)} total tiles for {year}")

    # Filter only MOD (Terra) data, there is also MYD(Aqua)
    mod_items = [item for item in items if item.id.startswith("MOD09A1")]
    print(f"Filtered to {len(mod_items)} MOD09A1 (Terra) tiles")

    # Run parallel threads
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(save_modis_item, item, out_dir) for item in mod_items]
        for _ in as_completed(futures):
            pass  
    print("All downloads complete!")

download_modis_hdf_year(
    year=2025,
    out_dir="/exports/geos.ed.ac.uk/palmer_group/nponomar/MODIS",
    min_lon=-9.48,
    max_lon=18.67,
    min_lat=39.76,
    max_lat=59.83
)