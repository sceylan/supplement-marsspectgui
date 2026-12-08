# -*- coding: utf-8 -*-
"""
The main window of the application. 

Authors: Savas Ceylan, ETH Zurich
"""
from PyQt5.QtWidgets import QMainWindow, QSplitter, QVBoxLayout
from PyQt5.QtWidgets import QGridLayout, QWidget, QTabWidget, QVBoxLayout
from .mainspectwidget import MainSpectralFittingWidget
from .mainoverlapwidget import MainOverlapWidget
import os
import logging

def mark_project_root():
    # Dump a hidden file to mark the project root directory
    # The file will also contain the absolute path to the root.
    with open(".marsspectgui-root", "w") as f:
        logging.getLogger().info(
            "[mainwindow.mark_project_root] Dumping the project" 
            "root directory to .marsspectgui-root")
        logging.getLogger().info("[mainwindow.mark_project_root] " + 
                                 os.path.abspath(".marsspectgui-root"))
        
        # This is the root directory of the project
        f.write("root=" + os.path.abspath(os.curdir) + "\n")
            
        # This is the directory where the events are saved
        f.write("events=" + os.path.abspath("./events"))

class MainWindow(QMainWindow):
    """ The main window of the application"""
    def __init__(self):
        super().__init__()

        # Mark the project root directory
        mark_project_root()

        # Create the main widget and set it as the central widget
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        # Create a QVBoxLayout for the main widget
        layout = QVBoxLayout(central_widget)    
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create a tab widget
        self.tab_widget = QTabWidget(self)

        # Add the main spectral fitting widget to the tab widget
        self.tab_widget.addTab(
            MainSpectralFittingWidget(), "Spectral fitting")
                
        # The widget to plot overlapped spectra
        self.tab_widget.addTab(
            MainOverlapWidget(), "Spectral comparison")
        
        # Add the tab widget to the layout
        layout.addWidget(self.tab_widget)
        
        # Set the window title
        self.setWindowTitle(
            "marsspectgui :: InSight spectral analysis")
        