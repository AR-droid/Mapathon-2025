# Guidelines for Sustainable Coastal Data Management

## 1. Data Standardization Framework
To ensure interoperability and long-term usability, all geospatial data should adhere to the following standards:

### Coordinate Reference Systems (CRS)
- **Storage**: Maintain raw data in its native Projected CRS (e.g., UTM Zone 43N, `EPSG:32643`) for accurate area/length calculations.
- **Distribution/Web**: Reproject to WGS84 (`EPSG:4326`) or Web Mercator (`EPSG:3857`) for web compatibility.
- **Metadata**: Always define the `.prj` file.

### Naming Conventions
Adopt a consistent naming schema:
`[SiteID]_[Parameter]_[Year]_[Version].extension`
- Example: `SiteA_HTL_2019_v1.shp`
- Avoid spaces; use underscores.
- Use ISO 8601 dates (YYYY-MM-DD) where applicable.

## 2. Metadata & Documentation
Every dataset must be accompanied by metadata compliant with **ISO 19115**.
- **Mandatory Fields**:
    - **Title**: Descriptive name.
    - **Date**: Collection or publication date.
    - **Abstract**: Brief summary of the data content.
    - **Lineage**: How the data was created (e.g., "Digitized from Satellite Imagery").
    - **Contact**: Data custodian information.

## 3. Storage Architecture
Transition from scattered file systems to centralized spatial databases.
- **Recommended Format**: OGC GeoPackage (`.gpkg`).
    - **Why?**: Open standard, supports vector/raster/attributes in one file, no 2GB limit like shapefiles, works in QGIS/ArcGIS/Python.
- **Folder Structure**:
    ```
    /Project_Root
      /Raw_Data       # IDOT Original Inputs
      /Processed      # Standardized & Reprojected (GeoPackage)
      /Metadata       # JSON/XML Catalogs
      /Scripts        # ETL Pipelines (Python)
    ```

## 4. Updates & Versioning
- **Versioning**: Never overwrite raw data. Use incrementing version numbers (v1.0, v1.1).
- **Automation**: Use scripts (like `extract_metadata.py`) to periodically scan and update the central catalog.
