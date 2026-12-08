# -*- coding: utf-8 -*-
"""
Dialog Interface for Subgrade LandXML Bridge (Dual CAD & GIS Export)
Author: Peggy Foster | Terra Hydro Technologies
"""

import os
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QFileDialog, QMessageBox, QLineEdit, QCheckBox
)
from qgis.gui import QgsMapLayerComboBox, QgsFieldComboBox
from qgis.core import QgsMapLayerProxyModel

class SubgradeLandXMLDialog(QDialog):
    def __init__(self, parent=None):
        super(SubgradeLandXMLDialog, self).__init__(parent)
        self.setWindowTitle("Subgrade Surface Bridge — Terra Hydro Technologies")
        self.setMinimumWidth(500)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        header = QLabel("<h3>Subgrade Surface Generator (CAD & GIS)</h3>"
                        "<p style='color: #64748b; font-size: 11px;'>"
                        "Terra Hydro Technologies &bull; Open Standards Subsurface Pipeline</p>")
        layout.addWidget(header)

        # Group 1: Point Source
        grp_input = QGroupBox("Geotechnical Point Source")
        layout_input = QVBoxLayout()

        layout_input.addWidget(QLabel("Select Point Layer (Boreholes / Piezometers):"))
        self.layer_combo = QgsMapLayerComboBox()
        self.layer_combo.setFilters(QgsMapLayerProxyModel.PointLayer)
        layout_input.addWidget(self.layer_combo)

        layout_input.addWidget(QLabel("Select Surface Elevation Field (Z / Piezometric Head):"))
        self.field_combo = QgsFieldComboBox()
        self.layer_combo.layerChanged.connect(self.field_combo.setLayer)
        if self.layer_combo.currentLayer():
            self.field_combo.setLayer(self.layer_combo.currentLayer())
        layout_input.addWidget(self.field_combo)

        grp_input.setLayout(layout_input)
        layout.addWidget(grp_input)

        # Group 2: Deliverable Formats & Output Destination
        grp_output = QGroupBox("Export Configuration & Deliverable Formats")
        layout_output = QVBoxLayout()

        layout_output.addWidget(QLabel("Surface Name (Civil 3D Prospector / GIS Layer):"))
        self.txt_surface_name = QLineEdit("EG_GROUNDWATER_TIN")
        layout_output.addWidget(self.txt_surface_name)

        # Deliverable Checkboxes
        layout_output.addWidget(QLabel("Select Deliverable Formats to Generate:"))
        self.chk_landxml = QCheckBox("Export 3D LandXML 1.2 Surface (*.xml) — Civil 3D / CAD")
        self.chk_landxml.setChecked(True)
        layout_output.addWidget(self.chk_landxml)

        self.chk_gpkg = QCheckBox("Export OGC GeoPackage Surface (*.gpkg) — QGIS / ArcGIS Pro")
        self.chk_gpkg.setChecked(True)
        layout_output.addWidget(self.chk_gpkg)

        layout_output.addWidget(QLabel("Base Destination File Path:"))
        h_file = QHBoxLayout()
        default_destination = os.path.join(os.path.expanduser("~"), "subgrade_surface.xml")
        self.txt_out_path = QLineEdit(default_destination)
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_destination)
        h_file.addWidget(self.txt_out_path)
        h_file.addWidget(btn_browse)
        layout_output.addLayout(h_file)

        grp_output.setLayout(layout_output)
        layout.addWidget(grp_output)

        # Action Buttons
        h_actions = QHBoxLayout()
        self.btn_export = QPushButton("Generate Selected Deliverables")
        self.btn_export.setStyleSheet("background-color: #d9531e; color: white; font-weight: bold; padding: 8px;")
        self.btn_cancel = QPushButton("Cancel")
        h_actions.addWidget(self.btn_cancel)
        h_actions.addWidget(self.btn_export)
        layout.addLayout(h_actions)

        footer = QLabel("<p style='color: #94a3b8; font-size: 10px; text-align: center; margin-top: 10px;'>"
                        "Universal CAD & GIS Interoperability &bull; terrahydrotechnologies.com</p>")
        align = getattr(Qt, 'AlignmentFlag', Qt).AlignCenter
        footer.setAlignment(align)
        layout.addWidget(footer)

        wa_ime = getattr(Qt.WidgetAttribute, 'WA_InputMethodEnabled', getattr(Qt, 'WA_InputMethodEnabled', None))
        if wa_ime is not None:
            self.txt_surface_name.setAttribute(wa_ime, False)
            self.txt_out_path.setAttribute(wa_ime, False)

        self.setLayout(layout)

    def browse_destination(self):
        curr = self.txt_out_path.text().strip() or os.path.join(os.path.expanduser("~"), "subgrade_surface.xml")
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Surface Deliverable", curr, "All Surface Files (*.xml *.gpkg);;LandXML (*.xml);;GeoPackage (*.gpkg)"
        )
        if file_path:
            self.txt_out_path.setText(os.path.normpath(file_path.strip()))

    def get_parameters(self):
        out = self.txt_out_path.text().strip() or os.path.join(os.path.expanduser("~"), "subgrade_surface.xml")
        return {
            "layer": self.layer_combo.currentLayer(),
            "field": self.field_combo.currentField(),
            "surface_name": self.txt_surface_name.text().strip() or "EG_GROUNDWATER_TIN",
            "output_path": os.path.normpath(out),
            "export_landxml": self.chk_landxml.isChecked(),
            "export_gpkg": self.chk_gpkg.isChecked()
        }
