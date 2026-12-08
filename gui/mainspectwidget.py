# -*- coding: utf-8 -*-
"""
The main window of the application. 

Authors: Savas Ceylan, ETH Zurich
"""
from PyQt5 import QtCore
from PyQt5.QtWidgets import QWidget, QSplitter, QVBoxLayout
import json
import os
import logging
import time
from core import fitter
from .widgets import SpectraControlPanel, EventControlPanel, FilterControlPanel
from .widgets import WaveformWidget, SpectraPlotWidget 
from .datapool import WaveformParameterPool, FittingParameterPool
from .helper import HandlerEventControlPanel, HandlerSpectraControlPanel
from .helper.mediators.seismediator import WaveformFilterWidgetMediator
from .helper.mediators.spectramediator import SpectralControlPanelMediator
from .helper.mediators.eventmediator import EventControlPanelMediator


def load_config():
    path = os.path.abspath(__file__)
    dir_path = os.path.dirname(path)

    with open(os.path.join(dir_path, 'config.json'), 'r+') as config_file:
        config = json.load(config_file)

        return config


class MainSpectralFittingWidget(QWidget):
    """
    The class responsible for creating all main control widgets, such as 
    filter and spectral fitting controls. This class also assigns the 
    mediators for widget communications or notifiers for direct action 
    invoking. This class itself does not manage any data, or widgets. 
    """
    def __init__(self):
        super().__init__()
        # Object to store parameters for filtering, data type etc.
        self.parameters = WaveformParameterPool()

        # Object to store spectral fitting parameters
        self.spect_fitting_param = FittingParameterPool()

        # Widgets to manage filtering and data control parameters
        self.filter_control_widget = FilterControlPanel()

        logging.getLogger().info(
            "[{}] Getting Fitter ready".format(self.get_class_name()))
        startup_time = time.time()

        # Read the config
        self.config = load_config()

        # Essential data and inventory paths
        path_to_quakeml = self.config['catalog']
        path_to_inventory = self.config['inventory']
        path_to_sds = self.config['sds-path']
        
        # The actual spectral fitter instance
        self.fitter = fitter.Fitter(fnam_quakeML=path_to_quakeml,
                                    fnam_inventory=path_to_inventory,
                                    path_sc3dir=path_to_sds,
                                    initial_event='S1415a',
                                    quality=('A', 'B', 'C'),
                                    type_select="noSF")
        logging.getLogger().info(
            "[{}] Getting Fitter ready...DONE".format(self.get_class_name()))

        logging.getLogger().info(
            "[{}] Initial setup".format(self.get_class_name()))
        # Create a vertical splitter
        splitter = QSplitter(QtCore.Qt.Horizontal)
        splitter.setStyleSheet("""QSplitter::handle {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0, stop:0 lightgray, stop:1 gray);
                border: 0px solid gray;
            }""")

        # Create the control panels for the left side
        self.event_control_widget = EventControlPanel(config=self.config)
        self.spectra_control_widget = SpectraControlPanel(config=self.config)

        # Create a graph widget for the top side. This widget
        # is a container for three individual plot widgets.
        self.seis_widget = WaveformWidget()
        
        # The widget collection for spectral plots
        self.spectra_plot_widget = SpectraPlotWidget()
        
        # Create widgets for the top and bottom panels
        left_panel = self.createLeftPanel()
        right_panel = self.createRightPanel()

        # Add widgets to the splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        
        # Set up layout for the main window
        layout = QVBoxLayout()
        layout.addWidget(splitter)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        
        self.setLayout(layout)
        layout.addStretch()

        # All observers need to be registered before any further
        # processing
        self._register_observers()

        # Now prepare for initial start-up run
        self.initialSetup()

        elapsed_time = int(time.time() - startup_time)
        logging.getLogger().info(
            "[MainWindow] Initial setup...DONE "
            "[{:.1f} s since start]".format(elapsed_time))

    def get_class_name(self):
        return self.__class__.__name__
    
    def initialSetup(self):
        # Check if output file exists. If not, create it.
        if not os.path.exists(self.config['fitting-output-file']):
            with open(self.config['fitting-output-file'], 'w+'):
                logging.getLogger().warning(
                    "[{}] The output file has been created".format(
                        self.__class__.__name__))

        # Allow each widget to do their own internal setup
        self.event_control_widget.initialSetup()
        self.filter_control_widget.initialSetup()
        self.spectra_control_widget.initialSetup()

        # Force to process the first event. This requires the Fitter
        # to run three times. 
        # TODO: This is to be refactored at a later stage.
        self.event_control_widget.update_options()
        self.filter_control_widget.update_options()
        self.spectra_control_widget.update_options()


    def _register_observers(self):
        # Assign the main manager for processing data
        self.filter_control_widget.registerFitter(self.fitter)
        self.event_control_widget.registerFitter(self.fitter)
        self.spectra_control_widget.registerFitter(self.fitter)
        self.spectra_plot_widget.registerFitter(self.fitter)

        # Register listeners/observers for updated parameters
        self.filter_control_widget.registerObserver(self.seis_widget)
        self.event_control_widget.registerObserver(self.seis_widget)
        self.spectra_control_widget.registerObserver(self.seis_widget)
        
        # Mediator between seis widget and filter control panel
        logging.getLogger().debug(
            "[{}] Set mediator for waveform widget".format(
            self.__class__.__name__))
        waveform_mediator = WaveformFilterWidgetMediator()
        waveform_mediator.registerFitter(fitter=self.fitter)
        waveform_mediator.registerColleagueWidgets(
            filter_widget=self.filter_control_widget,
            seis_widget=self.seis_widget)
        
        # Mediator for spectral control panel, seis widget, 
        # event control panel and plotting widgets; so, pretty 
        # much all main components.
        logging.getLogger().debug(
            "[{}] Set mediator for spectral widgets".format(
            self.__class__.__name__))
        spectra_mediator = SpectralControlPanelMediator()
        spectra_mediator.registerFitter(fitter=self.fitter)
        spectra_mediator.registerColleagueWidgets(
            control_panel_widget=self.spectra_control_widget,
            event_control_panel=self.event_control_widget,
            spectral_widget=self.spectra_plot_widget,
            seis_widget=self.seis_widget)
                        
        # Mediator for event control and filter panels
        logging.getLogger().debug(
            "[{}] Set mediator for event control panel".format(
            self.__class__.__name__))
        event_mediator = EventControlPanelMediator()
        event_mediator.registerFitter(self.fitter)
        event_mediator.registerColleagueWidgets(
            filter_widget=self.filter_control_widget,
            event_widget=self.event_control_widget,
            seis_widget=self.seis_widget,
            spect_control_widget=self.spectra_control_widget)
        
        # Pass the runtime parameters pool for storing widget values 
        # after user interaction.        
        self.filter_control_widget.registerParametersPool(
            self.parameters, self.spect_fitting_param)
        
        self.event_control_widget.registerParametersPool(
            self.parameters, self.spect_fitting_param)
        
        self.spectra_control_widget.registerParametersPool(
            self.parameters, self.spect_fitting_param)

        # Assign the helper classes for handling widget signals, 
        # visual processing etc.
        self.event_control_widget.registerHandler(
            HandlerEventControlPanel(
                fitter=self.fitter, view=self.event_control_widget))
        self.spectra_control_widget.registerHandler(
            HandlerSpectraControlPanel(
                fitter=self.fitter, view=self.spectra_control_widget))
        
    def createLeftPanel(self):
        # Create a layout for the left panel
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0 ,0, 0, 0)

        # Add the control panel and the vertical layout to the left layout
        left_layout.addWidget(self.event_control_widget, 0)
        left_layout.addWidget(self.spectra_control_widget, 0)
        
        # Create a container widget for the left layout
        left_panel = QWidget()
        left_panel.setLayout(left_layout)
        
        return left_panel


    def createRightPanel(self):
        # Create a vertical layout for the waveform widgets
        graph_layout = QVBoxLayout()
        graph_layout.setContentsMargins(0 ,0, 0, 0)

        # Add graph widgets to the vertical layout
        graph_layout.addWidget(self.filter_control_widget, 0)
        graph_layout.addWidget(self.seis_widget, 0)
        
        # Create a container widget and attach it with the layout.
        waveform_panel = QWidget()
        waveform_panel.setLayout(graph_layout)

        # Create a horizontal splitter 
        splitter = QSplitter(QtCore.Qt.Vertical)
        splitter.setStyleSheet("""QSplitter::handle {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1, stop:0 lightgray, stop:1 gray);
                border: 0px solid gray;
            }""")
        
        # Add the top (waveform) widget to this splitter
        splitter.addWidget(waveform_panel)
        splitter.addWidget(self.spectra_plot_widget)
        splitter.setSizes([400, 400])        

        return splitter
