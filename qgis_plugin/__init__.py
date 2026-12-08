# -*- coding: utf-8 -*-
"""
Subgrade Surface Bridge - QGIS Plugin Entry Point (Dual CAD & GIS Output)
Author: Peggy Foster | Terra Hydro Technologies
"""

import sys
import os
import xml.etree.ElementTree as ET
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QAction, QMessageBox
from qgis.core import (
    QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, 
    QgsProject, QgsFillSymbol, QgsVectorFileWriter
)

plugin_dir = os.path.dirname(__file__)
if plugin_dir not in sys.path:
    sys.path.insert(0, plugin_dir)

try:
    from .export import generate_landxml
except ImportError:
    from export import generate_landxml

from .dialog import SubgradeLandXMLDialog

def classFactory(iface):
    return SubgradeLandXMLPlugin(iface)

class SubgradeLandXMLPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.menu = None
        self.dlg = None

    def initGui(self):
        self.action = QAction("Subgrade Surface Generator (CAD/GIS)", self.iface.mainWindow())
        self.action.setObjectName("subgradeLandXMLAction")
        self.action.setStatusTip("Generate LandXML 1.2 and GeoPackage surfaces from point layers")
        self.action.triggered.connect(self.run)

        # Top-Level Main Menu
        menu_bar = self.iface.mainWindow().menuBar()
        self.menu = menu_bar.addMenu("&Terra Hydro Technologies")
        self.menu.addAction(self.action)

        # Plugins Menu and Toolbar
        self.iface.addPluginToMenu("&Terra Hydro Technologies", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.menu:
            self.iface.mainWindow().menuBar().removeAction(self.menu.menuAction())
        if self.action:
            self.iface.removePluginMenu("&Terra Hydro Technologies", self.action)
            self.iface.removeToolBarIcon(self.action)

    def run(self):
        self.dlg = SubgradeLandXMLDialog(self.iface.mainWindow())
        self.dlg.setWindowModality(getattr(Qt, 'WindowModality', Qt).NonModal)
        try:
            self.dlg.btn_export.clicked.disconnect()
        except Exception:
            pass
        self.dlg.btn_export.clicked.connect(self.execute_export)
        self.dlg.btn_cancel.clicked.connect(self.dlg.close)

        self.dlg.show()
        self.dlg.raise_()
        self.dlg.activateWindow()

    def execute_export(self):
        params = self.dlg.get_parameters()
        layer = params.get("layer")
        field_name = params.get("field")
        surface_name = params.get("surface_name")
        output_path = params.get("output_path")
        want_landxml = params.get("export_landxml", True)
        want_gpkg = params.get("export_gpkg", True)

        if not want_landxml and not want_gpkg:
            QMessageBox.warning(self.dlg, "Selection Error", "Please check at least one deliverable format (LandXML or GeoPackage).")
            return

        if not layer:
            QMessageBox.warning(self.dlg, "Input Error", "Please select a point layer from the dropdown.")
            return

        if not field_name:
            QMessageBox.warning(self.dlg, "Input Error", "Please select an elevation field.")
            return

        base_no_ext = os.path.splitext(output_path)[0]
        xml_path = base_no_ext + ".xml"
        gpkg_path = base_no_ext + ".gpkg"

        points = []
        for feat in layer.getFeatures():
            geom = feat.geometry()
            if geom and not geom.isEmpty():
                pt = geom.asPoint()
                raw_z = feat[field_name]
                try:
                    if raw_z is not None and str(raw_z).strip() != "":
                        z = float(raw_z)
                        points.append((str(feat.id()), pt.x(), pt.y(), z))
                except (ValueError, TypeError):
                    continue

        if len(points) < 3:
            QMessageBox.critical(self.dlg, "Triangulation Error", f"Found only {len(points)} valid points. At least 3 points are required.")
            return

        try:
            generated_files = []

            # 1. GENERATE LANDXML (IF CHECKED)
            if want_landxml:
                generate_landxml(points, surface_name, xml_path)
                generated_files.append(f"• 3D LandXML 1.2 (CAD): {xml_path}")

            # 2. BUILD QGIS 3D VECTOR LAYER
            if not os.path.exists(xml_path):
                generate_landxml(points, surface_name, xml_path)

            tree = ET.parse(xml_path)
            root = tree.getroot()
            ns = {'lx': 'http://www.landxml.org/schema/LandXML-1.2'}

            pts = {}
            for p in root.findall('.//lx:P', ns):
                pid = int(p.attrib['id'])
                vals = [float(v) for v in p.text.strip().split()]
                pts[pid] = QgsPointXY(vals[1], vals[0])

            crs_str = layer.crs().authid() if layer.crs().isValid() else "EPSG:2231"
            tin_layer = QgsVectorLayer(f"Polygon?crs={crs_str}", surface_name, "memory")
            pr = tin_layer.dataProvider()

            features = []
            for f in root.findall('.//lx:F', ns):
                indices = [int(i) for i in f.text.strip().split()]
                poly_pts = [pts[indices[0]], pts[indices[1]], pts[indices[2]], pts[indices[0]]]
                feat = QgsFeature()
                feat.setGeometry(QgsGeometry.fromPolygonXY([poly_pts]))
                features.append(feat)

            pr.addFeatures(features)
            tin_layer.updateExtents()

            symbol = QgsFillSymbol.createSimple({
                'color': '217,83,30,80',
                'outline_color': '#d9531e',
                'outline_width': '0.8'
            })
            tin_layer.renderer().setSymbol(symbol)

            # Clean up temp xml if user only requested GeoPackage
            if not want_landxml and os.path.exists(xml_path):
                os.remove(xml_path)

            # 3. GENERATE GEOPACKAGE (IF CHECKED)
            if want_gpkg:
                save_opts = QgsVectorFileWriter.SaveVectorOptions()
                save_opts.driverName = "GPKG"
                save_opts.layerName = surface_name
                QgsVectorFileWriter.writeAsVectorFormatV3(
                    tin_layer,
                    gpkg_path,
                    QgsProject.instance().transformContext(),
                    save_opts
                )
                generated_files.append(f"• OGC GeoPackage (GIS): {gpkg_path}")

            # 4. AUTO-LOAD TO MAP CANVAS
            QgsProject.instance().addMapLayer(tin_layer)
            self.iface.setActiveLayer(tin_layer)

            summary = "\n".join(generated_files)
            QMessageBox.information(
                self.dlg,
                "Deliverables Generated",
                f"Successfully generated subgrade surface deliverables!\n\n"
                f"{summary}\n\n"
                f"Rendered '{surface_name}' live on your QGIS map canvas."
            )
            self.iface.messageBar().pushSuccess("Terra Hydro", f"Deliverables generated for '{surface_name}'.")
            self.dlg.close()

        except Exception as e:
            QMessageBox.critical(self.dlg, "Generation Error", f"Failed to generate deliverables:\n\n{str(e)}")
