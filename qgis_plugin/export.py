"""
subgrade_landxml / export.py
Open-source bridge for generating LandXML 1.2 TIN Surfaces from point data.
Part of the Terra Hydro Technologies open geospatial initiative.
"""

import csv
import argparse
import os

def compute_triangles(points):
    """Computes TIN faces using native QGIS C++ GEOS or scipy fallback."""
    try:
        from qgis.core import QgsGeometry, QgsPointXY
        qpts = [QgsPointXY(float(p[1]), float(p[2])) for p in points]
        geom = QgsGeometry.fromMultiPointXY(qpts)
        d_geom = geom.delaunayTriangulation(0.0)
        
        faces = []
        for g in d_geom.asGeometryCollection():
            poly = g.asPolygon()
            if not poly or len(poly) == 0:
                continue
            ring = poly[0]
            if len(ring) < 3:
                continue
            
            tri_indices = []
            for vert in ring[:3]:
                vx, vy = vert.x(), vert.y()
                best_idx = None
                best_dist = 1e9
                for idx, p in enumerate(points):
                    dist_sq = (float(p[1]) - vx)**2 + (float(p[2]) - vy)**2
                    if dist_sq < best_dist:
                        best_dist = dist_sq
                        best_idx = idx + 1
                if best_idx is not None and best_dist < 1.0:
                    tri_indices.append(best_idx)
            
            if len(tri_indices) == 3:
                faces.append(tuple(tri_indices))
        return faces

    except Exception:
        from scipy.spatial import Delaunay
        import numpy as np
        coords = np.array([[float(p[1]), float(p[2])] for p in points])
        tri = Delaunay(coords)
        return [(int(s[0]) + 1, int(s[1]) + 1, int(s[2]) + 1) for s in tri.simplices]

def generate_landxml(points, surface_name, output_path):
    faces = compute_triangles(points)
    if len(faces) == 0:
        raise ValueError("Delaunay triangulation produced 0 faces. Check coordinate spacing.")
        
    xml = []
    xml.append('<?xml version="1.0" encoding="utf-8"?>')
    xml.append('<LandXML xmlns="http://www.landxml.org/schema/LandXML-1.2" version="1.2" date="2026-12-07">')
    xml.append('  <Units>')
    xml.append('    <Imperial linearUnit="foot" areaUnit="squareFoot" volumeUnit="cubicYard" temperatureUnit="fahrenheit" pressureUnit="inchHG"/>')
    xml.append('  </Units>')
    xml.append('  <Surfaces>')
    xml.append(f'    <Surface name="{surface_name}">')
    xml.append('      <Definition surfType="TIN">')
    
    xml.append('        <Pnts>')
    for idx, p in enumerate(points):
        # LandXML standard: Y (Northing) X (Easting) Z (Elevation)
        xml.append(f'          <P id="{idx + 1}">{float(p[2]):.4f} {float(p[1]):.4f} {float(p[3]):.4f}</P>')
    xml.append('        </Pnts>')
    
    xml.append('        <Faces>')
    for f in faces:
        xml.append(f'          <F>{f[0]} {f[1]} {f[2]}</F>')
    xml.append('        </Faces>')
    
    xml.append('      </Definition>')
    xml.append('    </Surface>')
    xml.append('  </Surfaces>')
    xml.append('</LandXML>')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(xml))
    print(f"[SUCCESS] Exported {len(points)} points and {len(faces)} TIN faces to {output_path}")

def load_csv(csv_path):
    pts = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            x_val = row.get('x') or row.get('Easting') or row.get('easting')
            y_val = row.get('y') or row.get('Northing') or row.get('northing')
            z_val = row.get('z') or row.get('Elevation') or row.get('elevation')
            pt_id = row.get('id') or row.get('Point_ID') or str(idx + 1)
            pts.append((pt_id, float(x_val), float(y_val), float(z_val)))
    return pts

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Export subgrade point data to LandXML 1.2 TIN surface.")
    parser.add_argument('--input', required=True, help="Input CSV path (columns: x, y, z or Easting, Northing, Elevation)")
    parser.add_argument('--output', required=True, help="Output LandXML path (*.xml)")
    parser.add_argument('--surface-name', default="EG_GROUNDWATER_TIN", help="Surface name for Civil 3D Prospector")
    args = parser.parse_args()
    
    pts = load_csv(args.input)
    generate_landxml(pts, args.surface_name, args.output)
