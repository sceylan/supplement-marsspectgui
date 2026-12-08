# -*- coding: utf-8 -*-
"""
The main window of the application. 

Authors: Savas Ceylan, ETH Zurich
"""
from PyQt5 import QtCore
from PyQt5.QtWidgets import QWidget, QSplitter, QHBoxLayout, QVBoxLayout
import json
import os
import logging
from .widgets import OverlapPlotWidget, OverlapControlPanel


def load_config():
    path = os.path.abspath(__file__)
    dir_path = os.path.dirname(path)

    with open(os.path.join(dir_path, 'config.json'), 'r+') as config_file:
        config = json.load(config_file)

        return config


class MainOverlapWidget(QWidget):
    """
    The container class for the widgets both for controlling and
    overlapping spectra for three components.  
    """
    def __init__(self):
        super().__init__()
        # Read the config
        self.config = load_config()

        # Create a vertical splitter
        splitter = QSplitter(QtCore.Qt.Horizontal)
        splitter.setStyleSheet("""QSplitter::handle {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0, stop:0 lightgray, stop:1 gray);
                border: 0px solid gray;
            }""")

        # Create the control panels for the left side
        self.overlap_control_widget = OverlapControlPanel(self.config)
        
        # The widget collection for spectral plots
        self.spectra_plot_widget = OverlapPlotWidget(self.config)
        
        # Register these two widgets to each other
        self.overlap_control_widget.registerPlotManager(
            self.spectra_plot_widget)
        self.spectra_plot_widget.registerOverlapControlPanel(
            self.overlap_control_widget)
        
        # Create widgets for the top and bottom panels
        left_panel = self.createLeftPanel()
        right_panel = self.createRightPanel()

        # Add widgets to the splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setContentsMargins(0, 0, 0, 0)
        
        # Set up layout for the main window
        layout = QVBoxLayout()
        layout.addWidget(splitter)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        
        self.setLayout(layout)

        # Setup tree and do initial calculations
        self.initialSetup()
       
    def get_class_name(self):
        return self.__class__.__name__
    
    def initialSetup(self):
        # Set up the tree widget for the events
        self.overlap_control_widget.setupTree()

        # Perform initial calculations
        self.overlap_control_widget.updateSpectraForAllEvents()
        
    def createLeftPanel(self):
        # Create a vertical layout for the left panel
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0 ,0, 0, 0)

        # Add the control panel 
        left_layout.addWidget(self.overlap_control_widget)
        
        # Create a container widget for the left layout
        left_panel = QWidget()
        left_panel.setLayout(left_layout)
        
        return left_panel

    def createRightPanel(self):
        # Create a horizontal layout for the right panel
        right_layout = QHBoxLayout()
        right_layout.setContentsMargins(0 ,0, 0, 0)

        # Add the plot widget container for the spectra
        right_layout.addWidget(self.spectra_plot_widget)
        right_layout.addStretch()

        # Create a container widget for the right layout
        right_panel = QWidget()
        right_panel.setLayout(right_layout)
        
        return right_panel
    