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
Click the green button above or **[Download the ZIP Archive](https://github.com/THTRVF/subgrade-landxml/archive/refs/heads/main.zip)** and extract it to your working folder.

#### 2. Run the Converter
Open your terminal/command prompt in that folder and run:
```bash
python export.py sample_boreholes.csv
