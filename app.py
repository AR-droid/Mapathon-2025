from flask import Flask, render_template, request, jsonify
import geopandas as gpd
import json
import os

app = Flask(__name__)

# Configuration
GPKG_FILE = "coastal_data.gpkg"
METADATA_TABLE = "dataset_metadata"

def get_db_layers():
    """Retrieve list of layers from the GeoPackage"""
    if not os.path.exists(GPKG_FILE):
        return []
    
    # We can use pyogrio.list_layers or fiona, but let's try reading the metadata table we created
    # If the metadata table exists, use it. Otherwise fall back to listing layers.
    import sqlite3
    try:
        conn = sqlite3.connect(GPKG_FILE)
        cursor = conn.cursor()
        # Check if table exists
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{METADATA_TABLE}';")
        if cursor.fetchone():
            cursor.execute(f"SELECT filename, layer_name, site, year, bounds FROM {METADATA_TABLE}")
            rows = cursor.fetchall()
            layers = []
            for row in rows:
                layers.append({
                    "filename": row[0],
                    "layer_name": row[1],
                    "site": row[2],
                    "year": row[3],
                    "bounds": row[4]
                })
            conn.close()
            return layers
        conn.close()
    except Exception as e:
        print(f"Error reading metadata: {e}")
        
    return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/catalog')
def get_catalog():
    """Return the catalog of available layers"""
    layers = get_db_layers()
    return jsonify(layers)

@app.route('/api/stats/<site_name>')
def get_site_stats(site_name):
    """Calculate statistics for a site (Length of HTL, CRZ, etc.)"""
    # Normalize site name from URL (e.g. "Site A" -> "site_a")
    clean_site_name = site_name.lower().replace(" ", "_")
    
    stats = {}
    
    # We look for layers matching this site in the metadata
    layers = get_db_layers()
    site_layers = [l for l in layers if clean_site_name in l['layer_name']]
    
    for layer in site_layers:
        try:
            year = layer['year']
            layer_name = layer['layer_name']
            
            gdf = gpd.read_file(GPKG_FILE, layer=layer_name)
            
            # Reproject to projected CRS for accurate length calculation if needed
            # The data was originally EPSG:32643 (Meters). 
            # If we converted to 4326 in DB, we should project back to something metric for calc.
            # But wait, we stored as 4326 in the ingest script.
            # So we project to 3857 (Web Mercator) or back to 32643 for calc.
            gdf_metric = gdf.to_crs("EPSG:32643") 
            
            # Group by Label if it exists, or Feature_Na
            category_col = 'Label' if 'Label' in gdf.columns else ('Feature_Na' if 'Feature_Na' in gdf.columns else None)
            
            if category_col:
                # Calculate Length in km
                summary = gdf_metric.dissolve(by=category_col).length / 1000.0
                stats[year] = summary.to_dict()
            else:
                stats[year] = {"Total": gdf_metric.length.sum() / 1000.0}
                
        except Exception as e:
            print(f"Stats Error for {layer['layer_name']}: {e}")
            stats[layer['layer_name']] = {"error": str(e)}
            
    return jsonify(stats)



@app.route('/api/layer/<layer_name>')
def get_layer(layer_name):
    """Return specific layer as GeoJSON"""
    try:
        # Read from GeoPackage
        gdf = gpd.read_file(GPKG_FILE, layer=layer_name)
        
        # Ensure it's WGS84 for Leaflet
        if gdf.crs and gdf.crs.to_string() != "EPSG:4326":
            gdf = gdf.to_crs("EPSG:4326")
            
        # Convert to GeoJSON
        geojson_str = gdf.to_json()
        return jsonify(json.loads(geojson_str))
        
    except Exception as e:
        return jsonify({"error": str(e)}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
