import geopandas as gpd
import pandas as pd
import json
import os


# Configuration
METADATA_FILE = "metadata_catalog.json"
OUTPUT_GPKG = "coastal_data.gpkg"
TARGET_CRS = "EPSG:4326"  # WGS84 for web compatibility

def ingest_data():
    if not os.path.exists(METADATA_FILE):
        print(f"Error: {METADATA_FILE} not found.")
        return

    with open(METADATA_FILE, 'r') as f:
        catalog = json.load(f)

    print(f"Initializing GeoPackage: {OUTPUT_GPKG}")
    
    # Track created layers to update metadata table later
    layer_registry = []

    for entry in catalog:
        filepath = entry['filepath']
        filename = entry['filename']
        site = entry['site']
        year = entry['year']
        
        print(f"Processing {filename}...")
        
        try:
            gdf = gpd.read_file(filepath)
            
            # Reproject
            if gdf.crs.to_string() != TARGET_CRS:
                print(f"  Reprojecting from {gdf.crs.to_string()} to {TARGET_CRS}")
                gdf = gdf.to_crs(TARGET_CRS)
            
            # Create a standardized layer name
            # e.g., site_a_2011, site_b_boundary
            clean_site = site.lower().replace(" ", "_")
            if "boundary" in filename.lower():
                layer_name = f"{clean_site}_boundary"
            else:
                layer_name = f"{clean_site}_{year}"
            
            # Write to GeoPackage
            gdf.to_file(OUTPUT_GPKG, layer=layer_name, driver="GPKG")
            print(f"  Saved layer: {layer_name}")
            
            entry['layer_name'] = layer_name
            layer_registry.append(entry)
            
        except Exception as e:
            print(f"  Failed to ingest {filename}: {e}")

    # Create a Metadata Table in the same GeoPackage (Non-spatial)
    print("Saving metadata table...")
    metadata_df = pd.DataFrame(layer_registry)
    # Convert lists to strings for storage
    metadata_df['bounds'] = metadata_df['bounds'].astype(str)
    metadata_df['geometry_type'] = metadata_df['geometry_type'].astype(str)
    metadata_df['columns'] = metadata_df['columns'].astype(str)
    
    # Use sqlalchemy to write non-spatial table to sqlite/gpkg
    # GeoPandas to_file supports writing dataframe without geometry if verified, 
    # but safest is to use sqlite connection or verify if gpd handles it.
    # Actually, gpd.to_file can write standard tables in some versions, but let's stick to sqlite3 for the metadata table to be safe 
    # or just simple pandas to_sql if we had an engine.
    # A simplified way for GPKG is using a separate library or just storing it as a separate file, 
    # BUT user wants "Structured metadata catalogue".
    
    # Let's try writing it as a layer without geometry if possible, or just use sqlite3
    import sqlite3
    conn = sqlite3.connect(OUTPUT_GPKG)
    metadata_df.to_sql("dataset_metadata", conn, if_exists="replace", index=False)
    conn.close()
    
    print("Ingestion complete.")

if __name__ == "__main__":
    ingest_data()
