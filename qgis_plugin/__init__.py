# -*- coding: utf-8 -*-
"""
Subgrade LandXML Bridge - QGIS Plugin Entry Point
Author: Peggy Foster | Terra Hydro Technologies
"""

import sys
import os
from qgis.PyQt.QtWidgets import QAction, QMessageBox
from qgis.PyQt.QtGui import QIcon
from qgis.core import Qgis

# Ensure parent directory is in sys.path so we can import export.py
plugin_dir = os.path.dirname(__file__)
parent_dir = os.path.abspath(os.path.join(plugin_dir, '..'))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from export import generate_landxml
from .dialog import SubgradeLandXMLDialog


def classFactory(iface):
    """QGIS plugin ignition hook."""
    return SubgradeLandXMLPlugin(iface)


class SubgradeLandXMLPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        """Register the plugin in QGIS Menus and Toolbar."""
        self.action = QAction("Subgrade LandXML 1.2 Surface Generator", self.iface.mainWindow())
        self.action.setObjectName("subgradeLandXMLAction")
        self.action.setStatusTip("Generate LandXML 1.2 TIN Surfaces for Civil 3D from point layers")
        self.action.triggered.connect(self.run)

        # Add to Plugins Menu and Toolbar
        self.iface.addPluginToMenu("&Terra Hydro Technologies", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        """Remove plugin actions on shutdown."""
        if self.action:
            self.iface.removePluginMenu("&Terra Hydro Technologies", self.action)
            self.iface.removeToolBarIcon(self.action)

    def run(self):
        """Open UI dialog, extract features, and execute LandXML generation."""
        dlg = SubgradeLandXMLDialog(self.iface.mainWindow())
        if not dlg.exec_():
            return  # User clicked Cancel

        params = dlg.get_parameters()
        layer = params.get("layer")
        field_name = params.get("field")
        surface_name = params.get("surface_name")
        output_path = params.get("output_path")

        # Validation
        if not layer:
            QMessageBox.warning(self.iface.mainWindow(), "Input Error", "Please select a valid point layer.")
            return

        if not field_name:
            QMessageBox.warning(self.iface.mainWindow(), "Input Error", "Please select an elevation / piezometric head attribute field.")
            return

        if not output_path:
            QMessageBox.warning(self.iface.mainWindow(), "Output Error", "Please specify a destination LandXML (*.xml) file path.")
            return

        # Extract Points from QGIS Layer
        points = []
        for idx, feat in enumerate(layer.getFeatures()):
            geom = feat.geometry()
            if geom and not geom.isEmpty():
                pt = geom.asPoint()
                raw_z = feat[field_name]
                try:
                    if raw_z is not None and str(raw_z).strip() != "":
                        z = float(raw_z)
                        pt_id = str(feat.id())
                        points.append((pt_id, pt.x(), pt.y(), z))
                except (ValueError, TypeError):
                    continue  # Skip invalid or non-numeric elevation values

        if len(points) < 3:
            QMessageBox.critical(
                self.iface.mainWindow(),
                "Triangulation Error",
                f"Only {len(points)} valid points found. Delaunay TIN triangulation requires at least 3 non-collinear points."
            )
            return

        # Execute Export via export.py engine
        try:
            generate_landxml(points, surface_name, output_path)

            # Success Alert
            msg = (f"Successfully generated LandXML 1.2 TIN Surface!\n\n"
                   f"• Surface Name: {surface_name}\n"
                   f"• Points Triangulated: {len(points)}\n"
                   f"• Output File: {output_path}\n\n"
                   f"Ready for native import into Autodesk Civil 3D (Insert -> LandXML).")
            QMessageBox.information(self.iface.mainWindow(), "Export Complete", msg)
            self.iface.messageBar().pushSuccess("Subgrade LandXML", f"Surface '{surface_name}' exported to {output_path}")

        except Exception as e:
            QMessageBox.critical(
                self.iface.mainWindow(),
                "Export Failure",
                f"An error occurred while generating LandXML surface:\n\n{str(e)}"
            )
