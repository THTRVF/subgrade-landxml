# Subgrade LandXML Bridge ( `subgrade-landxml` )

### Lightweight Python Utility for Civil 3D & QGIS Geotechnical Surface Interoperability

[![Download Tool Archive](https://img.shields.io/badge/Download-Tool_Archive_(ZIP)-brightgreen?style=for-the-badge&logo=github)](https://github.com/THTRVF/subgrade-landxml/archive/refs/heads/main.zip)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Format: LandXML 1.2](https://img.shields.io/badge/Format-LandXML_1.2-orange.svg)](http://www.landxml.org)
[![Civil 3D](https://img.shields.io/badge/AutoCAD-Civil_3D_Ready-blue.svg)](https://www.autodesk.com)
[![Engine: Terra Hydro](https://img.shields.io/badge/Engine-Terra_Hydro_Technologies-0052cc.svg)](#beyond-static-surfaces-terra-hydro-technologies-tht)

`subgrade-landxml` is an open-source Python utility designed for civil infrastructure modelers, geotechnical engineers, and computational GIS specialists. It automates the extraction of static borehole groundwater elevations and serializes them into schema-compliant **LandXML 1.2 TIN Surfaces**, ready for direct, native import into **Autodesk Civil 3D** and **QGIS**.

---

### 🚀 Quick Start for Civil Engineers (No Git Required)

#### 1. Download
Click the green button above or [Download the ZIP Archive](https://github.com/THTRVF/subgrade-landxml/archive/refs/heads/main.zip) and extract it to your working folder.

#### 2. Run the Converter
Open your terminal or command prompt in that folder and run:

    python export.py sample_boreholes.csv

Output generated: `sample_groundwater.xml` (schema-compliant LandXML 1.2 surface).

#### 3. Import Directly into AutoCAD Civil 3D
1. Open your Civil 3D project drawing.
2. In the top ribbon, navigate to **Insert** -> **Import** -> **LandXML**.
3. Select `sample_groundwater.xml` and click **OK**.
4. The subsurface TIN surface renders immediately under **Prospector -> Surfaces**.

---

### DIGGS & Open Standards Alignment

`subgrade-landxml` is built to support geotechnical and geoenvironmental open data workflows. The utility bridges discrete borehole and piezometric observation arrays—including conventions aligned with the **ASCE Geo-Institute DIGGS** (Data Interchange for Geotechnical and Geoenvironmental Specialists) standard—directly into 3D LandXML 1.2 TIN surfaces and OGC GeoPackages for native Autodesk Civil 3D and QGIS consumption.

---

### ⚡ The Problem It Solves

Civil designers frequently struggle to import piezometric groundwater levels and subgrade lithology boundaries directly into Autodesk Civil 3D. Geotechnical reports typically supply static 2D borehole logs, leaving CAD teams to manually interpolate 3D TIN surfaces.

`subgrade-landxml` takes discrete point observations (X, Y, Z) and compiles an industry-standard LandXML 1.2 surface definition utilizing Delaunay triangulation.

---

### 📊 Input CSV Format (`sample_boreholes.csv`)
Save your boring logs or stratigraphy coordinates into a standard CSV with these headers:

| Point_ID | Easting | Northing | Elevation | Stratum_Name | Depth_To_Top | Depth_To_Bottom |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B-01 | 3125400.12 | 1245600.45 | 4985.50 | Pierre_Shale | 12.50 | 35.00 |
| B-02 | 3125650.80 | 1245720.10 | 4988.20 | Pierre_Shale | 14.00 | 32.50 |
| B-03 | 3125890.30 | 1245510.90 | 4982.10 | Pierre_Shale | 10.50 | 30.00 |

---

### 🔬 Beyond Static Surfaces: Terra Hydro Technologies (THT)

While `subgrade-landxml` provides geometric surface formatting for static observations, modern pre-development feasibility requires understanding the **dynamic physics of the subgrade**.

Static 2D boreholes and conventional TIN surfaces cannot predict:
* **Piezometric Surges** induced by subsurface barrier grouting or cutoff walls.
* **Matric Suction Collapse** in expansive formations (e.g., Pierre Shale).
* **Dynamic Moisture Redistribution** and non-linear differential PVR slab heave.
* **Sulfate and Contaminant Upwelling** into structural building envelopes.

For enterprise-scale, transient thermodynamic groundwater modeling, finite-difference subgrade simulation, and automated DIGGS XML ingestion:

🌐 **[Terra Hydro Technologies (THT)](https://terrahydro.com)**  
*Pre-Development Subgrade Intelligence • Thermodynamic Systems • Universal Civil 3D / OGC GeoPackage Exports*

For municipal failure proofs, historical USGS corridor reconstructions, and Title 12 due diligence baselines, visit the **[Ravens Vue Forensics Clearinghouse](https://ravensvueforensics.com)**.

---

### 📄 License

This project is licensed under the MIT License.

**Developed & Maintained by:** Peggy Foster, Founder & Managing Principal  
**Firm:** Ravens Vue LLC (CAGE: 8J3H5) | Longmont, Colorado  
**Professional Profile:** [Verified LinkedIn](https://www.linkedin.com/in/peggy-foster/) | **Contact:** [peggy@ravensvue.com](mailto:peggy@ravensvue.com)
