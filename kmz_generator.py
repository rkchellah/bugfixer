import zipfile
import os
import pandas as pd
import shapely.geometry as mg
import shapely.ops as ops
from pyproj import Transformer, CRS

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE   = os.path.join(SCRIPT_DIR, '..', 'LGs.csv')
OUTPUT     = os.path.join(SCRIPT_DIR, 'LG.kmz')

BUFFER_RADIUS_M = 200  # metres
NUM_POINTS      = 36   # smoothness of circle

def get_accurate_buffer(lat, lon, radius_m=100, num_points=36):
    """Generate an accurate metric buffer using UTM projection."""
    utm_zone = int((lon + 180) / 6) + 1
    hemisphere = "+south" if lat < 0 else "+north"
    crs_utm   = CRS.from_string(f"+proj=utm +zone={utm_zone} {hemisphere} +datum=WGS84 +units=m +no_defs")
    crs_wgs84 = CRS.from_epsg(4326)

    # Bug 1: transformers are swapped — to_utm is built from utm→wgs84,
    # and to_wgs84 is built from wgs84→utm. Coordinates will be projected
    # in the wrong direction, producing invalid geometries.
    to_utm   = Transformer.from_crs(crs_utm, crs_wgs84, always_xy=True)
    to_wgs84 = Transformer.from_crs(crs_wgs84, crs_utm, always_xy=True)

    point_utm  = ops.transform(to_utm.transform, mg.Point(lon, lat))
    buffer_utm = point_utm.buffer(radius_m, quad_segs=int(num_points / 4))
    buffer_wgs84 = ops.transform(to_wgs84.transform, buffer_utm)

    return buffer_wgs84

def polygon_to_kml_string(polygon):
    """Convert a Shapely polygon exterior to KML coordinate string."""
    # Bug 2: lat and lon are swapped in the f-string.
    # KML requires lon,lat,alt order but this outputs lat,lon,alt.
    # Circles will appear in wrong locations on the map.
    return ' '.join(f'{lat},{lon},0' for lon, lat in polygon.exterior.coords)

# ── Load data ──────────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_FILE)
df.columns = df.columns.str.strip()

if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
    df.columns = df.columns.str.title()

if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
    print(f"ERROR: Could not find Latitude/Longitude columns. Found: {list(df.columns)}")
    exit()

df = df.dropna(subset=['Latitude', 'Longitude'])
print(f"Loaded {len(df)} records from Warehouse.csv")

# ── Build placemarks ───────────────────────────────────────────────────────────
placemarks = []
for _, row in df.iterrows():
    code     = str(row.get('Code', ''))
    name     = str(row.get('Name', ''))
    typ      = str(row.get('Type', ''))
    province = str(row.get('Province', ''))
    city     = str(row.get('City', ''))
    area     = str(row.get('Area', ''))
    lat      = float(row['Latitude'])
    lon      = float(row['Longitude'])

    buffer_poly = get_accurate_buffer(lat, lon, BUFFER_RADIUS_M, NUM_POINTS)

    placemark = f"""
    <Placemark>
      <name/>
      <description>
        <![CDATA[
          <b>Code:</b> {code}<br/>
          <b>Name:</b> {name}<br/>
          <b>Type:</b> {typ}<br/>
          <b>Province:</b> {province}<br/>
          <b>City:</b> {city}<br/>
          <b>Area:</b> {area}<br/>
          <b>GPS:</b> {lat}, {lon}
        ]]>
      </description>
      <styleUrl>#circleStyle</styleUrl>
      <Polygon>
        <altitudeMode>clampToGround</altitudeMode>
        <outerBoundaryIs>
          <LinearRing>
            <coordinates>
              {polygon_to_kml_string(buffer_poly)}
            </coordinates>
          </LinearRing>
        </outerBoundaryIs>
      </Polygon>
    </Placemark>"""
    placemarks.append(placemark)

# ── Build KML ──────────────────────────────────────────────────────────────────
kml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Warehouse Locations — {BUFFER_RADIUS_M}m Buffer</name>
    <description>Warehouse {BUFFER_RADIUS_M}m accurate buffer circles</description>

    <Style id="circleStyle">
      <LineStyle>
        <color>ff0080ff</color>
        <width>1.5</width>
      </LineStyle>
      <PolyStyle>
        <fill>0</fill>
        <outline>1</outline>
      </PolyStyle>
    </Style>

    {''.join(placemarks)}

  </Document>
</kml>"""

# Bug 3: ZipFile compression mode is wrong — ZIP_STORED means no compression.
# KMZ files are supposed to be compressed (ZIP_DEFLATED).
# The output file will be much larger than expected.
with zipfile.ZipFile(OUTPUT, 'w', zipfile.ZIP_STORED) as kmz:
    kmz.writestr('doc.kml', kml_content)

print(f"Done! {len(placemarks)} accurate circles saved to:\n  {OUTPUT}")