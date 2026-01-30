import os
import json
import geopandas as gpd
from datetime import datetime

def serialize_datetime(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

def extract_metadata(root_dir):
    catalog = []
    
    print(f"Scanning directory: {root_dir}")
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.lower().endswith(".shp"):
                filepath = os.path.join(dirpath, filename)
                print(f"Processing: {filepath}")
                
                try:
                    # Read the shapefile
                    gdf = gpd.read_file(filepath)
                    
                    # Extract basic info
                    crs = gdf.crs.to_string() if gdf.crs else "Unknown"
                    bounds = gdf.total_bounds.tolist() # [minx, miny, maxx, maxy]
                    feature_count = len(gdf)
                    geometry_type = gdf.geom_type.unique().tolist()
                    columns = list(gdf.columns)
                    
                    # Infer Year and Site from filename (Heuristic)
                    # Expected patterns: A_2011.shp, C_2019.shp, Site_1_Boundary.shp
                    year = "Unknown"
                    if "2011" in filename:
                        year = "2011"
                    elif "2019" in filename:
                        year = "2019"
                        
                    site = "Unknown"
                    if "A_" in filename or "Site_2" in filename: # Based on LOCATION_A having A_* and Site_2
                         site = "Site A" # Mapping observed structure
                    elif "C_" in filename or "Site_1" in filename: # Based on LOCATION_B having C_* and Site_1
                         site = "Site B"
                    
                    # Create Metadata Entry
                    entry = {
                        "filename": filename,
                        "filepath": filepath,
                        "site": site,
                        "year": year,
                        "crs": crs,
                        "bounds": bounds,
                        "feature_count": feature_count,
                        "geometry_type": geometry_type,
                        "columns": columns,
                        "scanned_at": datetime.now()
                    }
                    
                    catalog.append(entry)
                    print(f"  -> Success: {filename}")
                    
                except Exception as e:
                    print(f"  -> Error processing {filename}: {e}")
                    
    return catalog

if __name__ == "__main__":
    # Define root directories for different locations
    # Adjust these paths if necessary
    dirs_to_scan = [
        os.path.abspath("LOCATION_A"),
        os.path.abspath("LOCATION_B")
    ]
    
    full_catalog = []
    for d in dirs_to_scan:
        if os.path.exists(d):
            full_catalog.extend(extract_metadata(d))
        else:
            print(f"Warning: Directory not found: {d}")
            
    # Save to JSON
    output_file = "metadata_catalog.json"
    with open(output_file, 'w') as f:
        json.dump(full_catalog, f, default=serialize_datetime, indent=4)
        
    print(f"\nMetadata extraction complete. Saved {len(full_catalog)} entries to {output_file}")
