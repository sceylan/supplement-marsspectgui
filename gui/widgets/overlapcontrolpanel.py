# -*- coding: utf-8 -*-
"""
Authors: 
Savas Ceylan, ETH Zurich

A container PyQt widget for managing the control parameters
for plotting the spectra on top of each other.
"""
import logging
import json
import os
import numpy as np
import pyqtgraph as pg
from PyQt5 import QtCore
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (QVBoxLayout, QPushButton, QCheckBox,
                             QGridLayout, QLabel, QComboBox,
                             QHBoxLayout, QWidget, QPlainTextEdit)
from . import ControlPanel
from .widgetcore.checkboxtree import CheckBoxTree, CheckBoxTreeItem
from gui.helper.handlers.overlaphandler import CatalogHandler

def get_project_root():
    """ Find and returns the root directory of the project."""
    # Get the directory of the current script
    current_file = os.path.abspath(__file__)

    # Navigate upwards until we find the marker file
    while not os.path.exists(
        os.path.join(current_file, '.marsspectgui-root')):
        current_file = os.path.dirname(current_file)

        if current_file == "/":
            raise Exception("Could not find the project root directory.")
    
    return current_file

def get_events_dir():
    """ Returns the directory where the events are saved."""
    _root = get_project_root()
    _marker_file = os.path.join(_root, ".marsspectgui-root")

    with open(_marker_file, "r") as f:
        for line in f.readlines():
            if line.startswith("events"):
                return line.split("=")[1].strip()
            
def get_shortcut_events():
    """ Returns the directory where the events are saved."""
    _root = get_project_root()
    _marker_file = os.path.join(_root, "events_to_show_shortcut.txt")

    with open(_marker_file, "r") as f:
        return f.readlines()
            
class Syncronizer(QTimer):
    """ Class for syncronizing various tasks such as updating
    the tree widget, checking for data availability etc."""
    def __init__(self, master, parent=None):
        super().__init__(parent)
        self.master = master
        self._synced_methods_list = []
        self.scan_dir = get_events_dir()

    def add(self, method):
        self._synced_methods_list.append(method)

    def start(self, msec_interval=1000):
        self.timeout.connect(self._sync)
        self.setInterval(msec_interval)
        super().start()

    def _sync(self):
        for method in self._synced_methods_list:
            method()

class ColorLegend(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.layout)

        self.color_labels = []
        for i in range(6):
            label = QLabel()
            label.setAlignment(QtCore.Qt.AlignCenter)
            self.color_labels.append(label)
            self.layout.addWidget(label)

    def update(self, labels, colors):
        for label in self.color_labels:
            label.setText("")
            label.setStyleSheet("background-color: rgba(0,0,0,0);")

        for i, color in enumerate(colors):
            self.color_labels[i].setText(labels[i])

            self.color_labels[i].setStyleSheet(
                "background-color: rgba({},{},{},{});".format(
                    color.red(), color.green(), color.blue(), color.alpha()))
            
class OverlapControlPanel(ControlPanel):
    def __init__(self, config=None):
        super().__init__()

        self.config = config
        self.plot_manager = None
        self.fitter = None

        # Get where the events are saved
        self.events_dir = get_events_dir()

        # Results from the spectral fitting gui
        self.last_modified = None
        self.fitting_results = self.syncedLoadFittingResults()
        
        # Handler to ask for simple catalog tasks
        self.catalog_handler = CatalogHandler(overlap_control_panel=self)
        self.catalog_handler.read_catalog(
            path_to_quakeml=self.config['catalog'],
            quality=['A', 'B', 'C'], type_select="noSF")

        # This is where everything is stored, including the
        # events and their tree items
        self.events_dict = None
        self.buildEventDict()

        # Store the last spectra
        self.last_spectra_results = None

        # The layout for this widget
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Create widgets for control panel
        self.sync_button = QPushButton("Syncronize events")
        # self.layout.addWidget(self.sync_button)

         # Combobox for coloring the spectra
        self.color_by = QComboBox()
        keys = ['Phase', 'Event type', 'Event quality', 'Distance', 'Single color']
        values = ['phase', 'type', 'quality', 'distance', 'uniform']
        for key, value in zip(keys, values):
            self.color_by.addItem(key, value)
        self.color_by.setCurrentIndex(1)

        self.show_seismic_noise = QCheckBox("")
        self.show_seismic_noise.setChecked(False)
        self.show_whole_spectra = QCheckBox("")
        self.show_whole_spectra.setChecked(False)

        # Combobox for normalizations
        self.norm_per = QComboBox()
        keys = ['Phase', 'Component', 'Event']
        values = ['phase', 'component', 'event']
        for key, value in zip(keys, values):
            self.norm_per.addItem(key, value)
        self.norm_per.setCurrentIndex(0)

        self.norm_method = QComboBox()
        keys = ['Not normalized', 'Maximum [log; 0.1-9.0 Hz]', 
                'Area', 'Z-score', 'Remove mean', 'A0 correction']
        values = ['none', 'max-log', 'area', 'zscore', 'demean', 'A0-correction']
        for key, value in zip(keys, values):
            self.norm_method.addItem(key, value)
        self.norm_method.setCurrentIndex(0)

        # The combo box for grouping the events in the tree
        self.group_by = QComboBox()
        keys = ['Type only', 'Quality only', 'Quality then type', 
                'Type then quality', 'Distance->type->quality']
        values = ['type', 'quality', 'quality_type', 'type_quality', 'distance']
        for key, value in zip(keys, values):
            self.group_by.addItem(key, value)
        self.group_by.setCurrentIndex(3)

        # A multiline textbox for event names
        self.event_names_to_show = QPlainTextEdit()
        self.show_these_events = QPushButton("Show these events")

        # Legend for the colors which is a collection of
        # QLabel instances with background colors
        self.legend = ColorLegend()

        # Layout for the control widgets
        options_layout = QGridLayout()

        # NOTE: From the practice, it seems like we don't use these widgets 
        # NOTE: anymore. Uncomment if needed.
        # options_layout.addWidget(QLabel("Shortcut to\nevents to show:"), 0, 0)
        # options_layout.addWidget(self.event_names_to_show, 0, 1)
        # options_layout.addWidget(self.show_these_events, 2, 1)
        
        options_layout.addWidget(QLabel("Color by:"), 3, 0)
        options_layout.addWidget(self.color_by, 3, 1)
        options_layout.addWidget(self.legend, 4, 1)
        
        # NOTE: For now we don't need to normalize per anything.
        # NOTE: Uncomment the following lines if needed
        # options_layout.addWidget(QLabel("Normalize per:"), 4, 0)
        # options_layout.addWidget(self.norm_per, 4, 1)
        
        options_layout.addWidget(QLabel("Normalize:"), 5, 0)
        options_layout.addWidget(self.norm_method, 5, 1)
        
        options_layout.addWidget(QLabel("Show the whole spectra:"), 6, 0)
        options_layout.addWidget(self.show_whole_spectra, 6, 1)

        options_layout.addWidget(QLabel("Show seismic noise:"), 7, 0)
        options_layout.addWidget(self.show_seismic_noise, 7, 1)

        options_layout.addWidget(QLabel("Group by:"), 8, 0)
        options_layout.addWidget(self.group_by, 8, 1)
        
        self.layout.addLayout(options_layout)
        
        # The tree widget for selecting the events
        self.tree = CheckBoxTree()
        self.layout.addWidget(self.tree)
        
        # Start the timer for syncronizing tasks
        self.startSyncronizer()

        # Connect widget signals
        self.connectAllSignals()

        # Fill in the events to show for shortcut purposes 
        self.syncedEventToShowShorcut()

    def frequencyRange(self, event_name):
        """ Return the frequency range of the event with the given name."""
        if event_name not in self.events_dict:
            return None
        return self.events_dict[event_name]['frequency_range']
    
    def registerPlotManager(self, plot_manager):
        """ Register the plot manager object."""
        self.plot_manager = plot_manager

        if self.plot_manager.overlap_control_panel is None:
            self.plot_manager.overlap_control_panel = self
        
    def startSyncronizer(self):
        """ Registers the tasks that needs to run in the background
        then starts the timer."""
        # Create a QTimer to syncronize various tasks
        self.syncronizer = Syncronizer(master=self, parent=self)

        # Checks if any events are processed.
        self.syncronizer.add(self.syncedScanDataAvailability)
        self.syncronizer.add(self.syncedLoadFittingResults)

        # Start the timer
        self.syncronizer.start(msec_interval=3000)

    def syncedEventToShowShorcut(self):
        """ Shortcut for showing the events."""
        events = get_shortcut_events()

        # Convert the list to a string
        events = "".join(events)

        self.event_names_to_show.setPlainText(events)

    def getLegend(self):
        return self.legend
    
    def updateLegend(self):
        """ Update the legend for the plot items """
        color_by = self.getColorBy()
        colors = [pen.color() for pen in self.plot_manager.pens[color_by].values()]
        labels = list(self.plot_manager.pens[color_by].keys())

        self.getLegend().update(labels, colors)

    def connectAllSignals(self):
        self.group_by.currentIndexChanged.connect(self.setupTree)
        self.color_by.currentIndexChanged.connect(self.handleColorChanged)
        self.norm_method.currentIndexChanged.connect(self.handleNormalizationChanged)
        self.show_seismic_noise.stateChanged.connect(self.handleShowSeismicNoiseChanged)
        self.show_whole_spectra.stateChanged.connect(self.handleShowWholeSpectraChanged)
        self.tree.itemChanged.connect(self.handleTreeItemChanged)
        self.tree.itemSelectionChanged.connect(self.highlightSpectra)
        # self.tree.itemClicked.connect(self.toggleHighlight)
        self.show_these_events.clicked.connect(self.handleShowTheseEvents)

    def disconnectAllSignals(self):
        try:
            self.group_by.currentIndexChanged.disconnect(self.setupTree)
            self.color_by.currentIndexChanged.disconnect(self.handleColorChanged)
            self.norm_method.currentIndexChanged.disconnect(self.handleNormalizationChanged)
            self.show_seismic_noise.stateChanged.disconnect(self.handleShowSeismicNoiseChanged)
            self.show_whole_spectra.stateChanged.disconnect(self.handleShowWholeSpectraChanged)
            self.tree.itemChanged.disconnect(self.handleTreeItemChanged)
            self.tree.itemSelectionChanged.disconnect(self.highlightSpectra)
            # self.tree.itemClicked.disconnect(self.toggleHighlight)
            self.show_these_events.clicked.disconnect(self.handleShowTheseEvents)
        except:
            pass

    def handleShowTheseEvents(self):
        """ Handle the show these events button clicked."""
        event_names = self.event_names_to_show.toPlainText()

        # Replace the new line characters with commas
        event_names = event_names.replace("\n", ",")
        event_names = event_names.split(",")
        event_names = [name.strip() for name in event_names]

        # Uncheck all the events
        for event_name in self.events_dict:
            item = self.findMarssquakeInTree(
                self.getCatalogHandler().get_long_name(
                    self.events_dict[event_name]['event']))
            if item:
                item.setCheckState(0, QtCore.Qt.Unchecked)
                self.handleTreeItemChanged(item, 0)
        
        # Now check only the events in the list
        for event_name in event_names:
            if event_name in self.events_dict:
                item = self.findMarssquakeInTree(
                    self.getCatalogHandler().get_long_name(
                        self.events_dict[event_name]['event']))
                if item:
                    item.setCheckState(0, QtCore.Qt.Checked)
                    self.handleTreeItemChanged(item, 0)

        # Save the event names back to the file
        _root = get_project_root()
        _marker_file = os.path.join(_root, "events_to_show_shortcut.txt")
        with open(_marker_file, "w") as f:
            f.write(self.event_names_to_show.toPlainText())

    def handleTreeItemChanged(self, item, column):
        """ Handle the tree item changed."""
        # Get the real event name from the tree item
        event_name = item.data(0, QtCore.Qt.UserRole)
        
        # Store the current check state of the item
        if event_name is not None:
            self.events_dict[event_name]['was_checked'] = \
                item.checkState(column) == QtCore.Qt.Checked
            
            # Find the other nodes with the same name. Check or uncheck 
            # them depending on the state of the first node.
            for other_item in self.tree.findItems(item.text(0),
                QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive):
                if other_item != item:
                    other_item.setCheckState(0, item.checkState(0))
                    # self.handleTreeItemChanged(other_item, 0)

        self.setSpectraVisible(item, column)

    def handleShowSeismicNoiseChanged(self):
        """ Handle the show seismic noise option changed."""
        self.updateSpectraForAllEvents(recalculate=False)

    def handleNormalizationChanged(self):
        """ Handle the normalization option changed."""
        self.updateSpectraForAllEvents(recalculate=False)

    def handleColorChanged(self):
        """ Handle the color by option changed."""
        self.updateSpectraForAllEvents(recalculate=False)

    def handleShowWholeSpectraChanged(self):
        """ Handle the show whole spectra option changed."""
        self.updateSpectraForAllEvents(recalculate=False)

    def showSeismicNoise(self):
        """ Return the current show seismic noise option."""
        return self.show_seismic_noise.isChecked()
    
    def showWholeSpectra(self):
        """ Return the current show whole spectra option."""
        return self.show_whole_spectra.isChecked()
    
    def getColorBy(self):
        """ Return the current color by option."""
        current_index = self.color_by.currentIndex()
        return self.color_by.itemData(current_index)
    
    def getGroupBy(self):
        """ Return the current group by option."""
        current_index = self.group_by.currentIndex()
        return self.group_by.itemData(current_index)
    
    def normalizeBy(self):
        """ Return the current normalization option."""
        current_index = self.norm_method.currentIndex()
        return self.norm_method.itemData(current_index)
    
    def setCatalogHandler(self, catalog_handler):
        """ Set the catalog handler."""
        self.catalog_handler = catalog_handler

    def getCatalogHandler(self):
        """ Return the catalog handler."""
        return self.catalog_handler
    
    def getA0Uncertainty(self, event_name):
        """ Return the A0 uncertainty of the event with the given name."""
        _low = None
        _high = None

        if event_name in self.events_dict:
            if 'A0-low' in self.fitting_results[event_name]:
                _low = self.fitting_results[event_name]['A0-low'],
            if 'A0-high' in self.fitting_results[event_name]:
                _high = self.fitting_results[event_name]['A0-high']
        
        return _low, _high

    def buildEventDict(self):
        # Create a dict of all basic event metadata such as
        # type, quality, name etc. and create a tree item for
        # each event. Do not add them to the tree yet. We will
        # do it depending how user wants the events grouped using
        # the group_by combobox.
        handler = self.getCatalogHandler()
        self.events_dict = {}
        for event in self.getCatalogHandler().get_events():
            self.events_dict[event.name] = {
                'event': event, 'plot_items': None, 'stream': None,
                'type': handler.get_event_type(event),
                'quality': handler.get_event_quality(event),
                'distance': handler.get_event_distance(event),
                'name': handler.get_event_name(event),
                'A0-low': self.getA0Uncertainty(event.name)[0],
                'A0-high': self.getA0Uncertainty(event.name)[1],
                'was_checked': None, 'frequency_range': None}
            
    def getPathForEvent(self, event_name):
        """ Check if the event is saved in the events directory."""
        if self.isEventSaved(event_name):
            return os.path.join(self.events_dir, event_name)
        return None
    
    def isEventSaved(self, event_name):
        """ Check if the event is saved in the events directory."""
        _path = os.path.join(self.events_dir, event_name)
        _waveform_path = os.path.join(_path, "waveforms")
        _data_path = os.path.join(_waveform_path, "waveforms_VBB.mseed")
        _event_json = os.path.join(_path, event_name + ".json")
        # Check if the event directory, waveform directory and
        # the waveform mseed file exists. Otherwise, this event is not
        # properly processed.
        if os.path.exists(_path) and os.path.exists(_waveform_path) and \
            os.path.exists(_data_path) and os.path.exists(_event_json):
            return _path
        else:
            return None
    
    def eventQuality(self, event_name):
        """ Return the quality of the event with the given name."""
        return self.events_dict[event_name]['quality']
    
    def eventDistance(self, event_name):    
        """ Return the distance of the event with the given name."""
        return self.events_dict[event_name]['distance']
    
    def eventType(self, event_name):
        """ Return the type of the event with the given name."""
        return self.events_dict[event_name]['type']
    
    def A0Uncertainty(self, event_name):
        """ Return the A0 uncertainty of the event with the given name."""
        _low = self.events_dict[event_name]['A0-low']
        _high = self.events_dict[event_name]['A0-high']
        return _low, _high
    
    def findMarssquakeInTree(self, event_label):
        """ Find the event in the tree widget."""
        items = self.tree.findItems(
            event_label, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive)

        if len(items) == 0:
            return None
        else:
            return items[0]
        
    def setEventPlotItems(self, event_name, plot_items):
        """ Set the plot items for the event with the given name."""
        self.events_dict[event_name]['plot_items'] = plot_items

    def createMarsquakeForTree(self, event_name, event_label):
        """ Add the event to the tree widget."""
        if self.isEventSaved(event_name):
            # If the event is saved in the events directory
            # then add an active and checked tree item
            child = CheckBoxTreeItem([event_label])
            child.setData(0, QtCore.Qt.UserRole, event_name)

            if self.events_dict[event_name]['was_checked'] is None:
                pass
            else:
                # If the event is checked/unchecked before, preserve it
                if self.events_dict[event_name]['was_checked']:
                    child.setCheckState(0, QtCore.Qt.Checked)
                    self.events_dict[event_name]['was_checked'] = True
                else:
                    child.setCheckState(0, QtCore.Qt.Unchecked)
                    self.events_dict[event_name]['was_checked'] = False
        else:
            # If the event is not saved in the events directory
            # then add a disabled and unchecked tree item
            child = CheckBoxTreeItem([event_label])
            child.setCheckState(0, QtCore.Qt.Unchecked)
            child.setDisabled(True)
            child.setData(0, QtCore.Qt.UserRole, event_name)
            self.events_dict[event_name]['was_checked'] = False

        # Adjust the state of the parent item for checkbox state
        self.tree.checkParent(child)

        return child

    def _count_children(self, d):
        """ Recursively counts the elements in the tree"""
        total_count = 0
        for key, value in d.items():
            if isinstance(value, dict):
                # If the value is a dictionary, recursively count its elements
                total_count += self._count_children(value)
            elif isinstance(value, list):
                # If the value is a list, add the number of elements in the list
                total_count += len(value)
            else:
                # If the value is neither dict nor list, you might want to handle it differently
                # For now, we'll ignore non-list non-dict data if present
                pass
        return total_count

    def setupTree(self):
        """ Fills tree widget with events according to the way
        user want to see. """
        self.tree.clear()

        # Get the grouped events from the catalog handler
        handler = self.getCatalogHandler()

        grouped = handler.group_events_by(
            group_by=self.getGroupBy(), events_dict=self.events_dict)

        # A copy of the main dict just for counting the children,
        # i.e. events in each group
        copied_dict = grouped.copy()

        # Add each group and its events to the tree
        for key, value in grouped.items():
            # Count the number events to be displayed in the tree
            if isinstance(value, list):
                nr_children = len(value)
            elif isinstance(value, dict):
                nr_children = self._count_children(copied_dict[key])

            # Add the top level item
            item = CheckBoxTreeItem([key + ' (' + str(nr_children) + ')'])
            item.setData(0, QtCore.Qt.UserRole, None)
            self.tree.addTopLevelItem(item)
            
            # value is a list of dicts with event attributes grouped once;
            # e.g. type -> events
            if isinstance(value, list):
                for ev_dict in value: 
                    event = ev_dict['event']
                    long_name = handler.get_long_name(event)
                    
                    child = self.createMarsquakeForTree(
                        event_name=event.name, event_label=long_name)
                    
                    # Check the event's waveform availability. Store the 
                    # mseed file in the event dict.
                    if not self.events_dict[event.name]['stream']:
                        self.loadWaveforms(event.name)

                    item.addChild(child)

            # value is a dict of dicts with event attributes grouped twice; 
            # e.g. quality -> type -> events
            elif isinstance(value, dict):
                for key, value in value.items():
                    # If the value is a nested dict, then we are at the second
                    # level. The length should reflect the number of elements
                    # in the nested dict.
                    _len_of_value = 0
                    if isinstance(value, dict):
                        for _, _value in value.items():
                            _len_of_value += len(_value)
                    else:
                        _len_of_value = len(value)

                    child = CheckBoxTreeItem([key + ' (' + str(_len_of_value) + ')'])
                    child.setData(0, QtCore.Qt.UserRole, None)

                    item.addChild(child)

                    # This is the second level check for the tree to allow for
                    # the third level of grouping: e.g. distance->type->quality->events
                    if isinstance(value, list):
                        for ev_dict in value: 
                            event = ev_dict['event']
                            long_name = handler.get_long_name(event)

                            grandchild = self.createMarsquakeForTree(
                                event_name=event.name, event_label=long_name)

                            # Check the event's waveform availability. Store the mseed
                            # file in the event dict.
                            if not self.events_dict[event.name]['stream']:
                                self.loadWaveforms(event.name)

                            child.addChild(grandchild)
                    
                    elif isinstance(value, dict):
                        for key, value in value.items():
                            grandchild = CheckBoxTreeItem([key + ' (' + str(len(value)) + ')'])
                            grandchild.setData(0, QtCore.Qt.UserRole, None)

                            child.addChild(grandchild)

                            for ev_dict in value:
                                event = ev_dict['event']
                                long_name = handler.get_long_name(event)

                                greatgrandchild = self.createMarsquakeForTree(
                                    event_name=event.name, event_label=long_name)

                                # Check the event's waveform availability. Store the mseed
                                # file in the event dict.
                                if not self.events_dict[event.name]['stream']:
                                    self.loadWaveforms(event.name)

                                grandchild.addChild(greatgrandchild)

        # Always create an impact node for the tree
        item = CheckBoxTreeItem(["Impacts"])
        item.setData(0, QtCore.Qt.UserRole, None)
        self.tree.insertTopLevelItem(0, item)
        
        for _impact in ['S1000a', 'S1094b', 'S1034a', 'S1160a', 
                        'S0986c', 'S0981c', 'S0793a', 'S0533a']:
            for _event in self.getCatalogHandler().get_events():
                if _event.name == _impact:
                    long_name = self.getCatalogHandler().get_long_name(_event)
                    child = self.createMarsquakeForTree(
                        event_name=_event.name, event_label=long_name)
                    item.addChild(child)
            
                    # Check the event's waveform availability. Store the 
                    # mseed file in the event dict.
                    if not self.events_dict[_event.name]['stream']:
                        self.loadWaveforms(_event.name)
        
    def loadWaveforms(self, event_name):
        """ Load the waveforms of the event from the preprocessed data."""
        path = self.getPathForEvent(event_name)
        if path:
            mseed_file = os.path.join(path, "waveforms", "waveforms_VBB.mseed")
            self.events_dict[event_name]['stream'] = \
                self.getCatalogHandler().read_waveforms(mseed_file)
            return True
        
        else:
            self.events_dict[event_name]['stream'] = None
            return False

    def plotManager(self):
        """ Return the plot manager."""
        return self.plot_manager
        
    def getEventPlotItems(self, event_name):
        """ Return the plot items of the event with the given name."""
        if event_name not in self.events_dict:
            return None
        return self.events_dict[event_name]['plot_items']
    
    def toggleHighlight(self):
        """ Toggle the highlight of the spectra."""
        print('item clicked')
        if len(self.tree.selectedItems()) == 0:
            return
        
        item = self.tree.selectedItems()[0]

        if item is None:
            return
        
        event_name = self.getEventNameFromItem(item)

        if event_name is None:
            return
        
        # Only toogle if the same event is clicked
        if self.plotManager().getHighlightedEventName() == event_name:
            plot_items = self.getEventPlotItems(event_name)
            self.plotManager().toggleHighlight(event_name, plot_items)

    def highlightSpectra(self):
        """ Highlight the spectra plot items of the selected event."""
        if len(self.tree.selectedItems()) == 0:
            return
                
        item = self.tree.selectedItems()[0]
        event_name = self.getEventNameFromItem(item)
        
        # No need to highlight if the event is not visible
        # or a non-event item is selected
        if event_name is None or self.isEventVisible(event_name) == False:
            return
        
        plot_items = self.getEventPlotItems(event_name)
        self.plotManager().highlightSpectra(event_name, plot_items)
        
        # Unhighlight the previously highlighted items
        previous_highlighted = self.plotManager().getHighlightedItems()
        previous_event_name = self.plotManager().getHighlightedEventName()
        
        if previous_highlighted and previous_event_name != event_name:
            self.plotManager().unhighlightSpectra(
                previous_event_name, previous_highlighted)
            self.plotManager().is_highlighted = False

        # Set the highlighted items and event name
        self.plotManager().setHighlightedItems(plot_items)
        self.plotManager().setHighlightedEventName(event_name)
        
        # # Get the other items for all events text and remove the hover effect
        # for event in self.getCatalogHandler().get_events():
        #     long_name = self.getCatalogHandler().get_long_name(event)
        #     other_item = self.findMarssquakeInTree(long_name)

        #     if other_item != item:
        #         other_event_name = self.getEventNameFromItem(other_item)
        #         if other_event_name is None or other_event_name == event_name or \
        #             self.isEventVisible(other_event_name) == False:
        #             continue
        #         else:
        #             plot_items = self.getEventPlotItems(other_event_name)
        #             self.plotManager().unhighlightSpectra(other_event_name, plot_items)

                    
    def getEventNameFromItem(self, item):
        """ Return the event name from the tree item."""
        if item is None:
            return None
        return item.data(0, QtCore.Qt.UserRole)
    
    def isEventVisible(self, event_name):
        # Find the tree item for the event
        long_name = self.getCatalogHandler().get_long_name(
            self.events_dict[event_name]['event'])
        item = self.findMarssquakeInTree(long_name)

        return item.checkState(0) == QtCore.Qt.Checked
    
    def setSpectraVisible(self, item, column):
        """ Set the visibility of the spectra of the event with the given name."""
        if item.checkState(column) == QtCore.Qt.Checked:
            # If the item is checked, then set the plot items visible
            event_name = item.data(0, QtCore.Qt.UserRole)
            # self.plotManager().setSpectraVisible(event_name, True)

            if event_name is not None:
                self.updateSpectra(event_name, recalculate=False)
                self.plotManager().setSpectraVisible(event_name, True)
        else:
            # If the item is unchecked, then set the plot items invisible
            event_name = item.data(0, QtCore.Qt.UserRole)
            
            if event_name is not None:
                self.plotManager().setSpectraVisible(event_name, False)

    def updateSpectraForAllEvents(self, recalculate=True):
        """ Update the spectra of all events."""
        for event_name in self.events_dict:
            event = self.events_dict[event_name]['event']
            long_name = self.getCatalogHandler().get_long_name(event)

            item = self.findMarssquakeInTree(long_name)
            
            # If the item is not None, is checked and not disabled
            if item and item.checkState(0) == QtCore.Qt.Checked and \
                not item.isDisabled():
                self.updateSpectra(event_name, recalculate=recalculate)

        # Re-scale the y-axis of the plot widget only when all
        # spectra are updated and spectra is not trimmed. 
        # This is heavy on the CPU.
        if self.showWholeSpectra():
            self.plotManager().plot_collections['Z']['P'].plot_widget.autoRange()

        # Update the legend 
        self.updateLegend()

        # Update line thicknesses for the clicked event
        try:
            self.highlightSpectra()
        except:
            pass

    def updateSpectra(self, event_name, recalculate=True):
        """ Update the spectra of the event with the given name."""
        if self.events_dict[event_name]['stream']:
            if self.isEventSaved(event_name=event_name):
                stream = self.events_dict[event_name]['stream']

                if event_name in self.fitting_results:
                    event_info = self.fitting_results[event_name]

                    # Sometimes we don't need to recalculate the spectra
                    # such as for changing the color by option. In that case
                    # we can use the last calculated spectra.
                    if self.last_spectra_results is None or recalculate:
                        results = self.getCatalogHandler().calculate_spectra(
                            stream, event_info, winlen_sec=20, overlap=0.5, padding=0.5)
                        
                        # Store the last spectra
                        if self.last_spectra_results is None:
                            self.last_spectra_results = {}
                        self.last_spectra_results[event_name] = results
                    
                    # Update the plot items with the lastest spectra
                    if not self.showWholeSpectra():
                        freq_ranges = {}
                        # Collect the fmin and fmax values for each event and phase
                        # to be used for trimming the spectra
                        for component in ['Z', 'N', 'E']:
                            freq_ranges[component] = {}
                            for phase in ['P', 'S']:
                                freq_ranges[component][phase] = \
                                    (self.fitting_results[event_name][component]['fmin' + phase],
                                     self.fitting_results[event_name][component]['fmax' + phase])
                    
                    else:
                        freq_ranges = None

                    self.plotManager().updateSpectra(
                        self.last_spectra_results[event_name], event_name, 
                        self.events_dict[event_name]['plot_items'],
                        trim_spectra=freq_ranges)
                    
                    self.plotManager().updateAnalysis(
                        self.last_spectra_results[event_name], event_name, 
                        self.events_dict[event_name]['plot_items'])

                else:
                    logging.getLogger().error(
                        "[{}] Waveforms exist but the event is not processed with this GUI: {}".format(
                        self.__class__.__name__, event_name))
        else:
            logging.getLogger().error(
                "[{}] No waveform data for event: {}".format(
                    self.__class__.__name__, event_name))
            
    def syncedLoadFittingResults(self):
        """
        Loads the fitting results from the specified fitting output file.
        If the file exists and has been modified since the last load, the 
        results are read and stored in the 'fitting_results' attribute.
        """
        if self.config['fitting-output-file']:
            if os.path.exists(self.config['fitting-output-file']):
                last_modified = os.path.getmtime(self.config['fitting-output-file'])
                
                if self.last_modified is None or last_modified != self.last_modified:
                    logging.getLogger().info(
                        "[{}] Reading the fitting results".format(
                            self.__class__.__name__))
                        
                    with open(self.config['fitting-output-file'], "r") as f:
                        self.fitting_results = json.load(f)
                        self.last_modified = last_modified

                    logging.getLogger().info(
                        "[{}] Reading the fitting results is successful".format(
                            self.__class__.__name__))
                    
                    return self.fitting_results
                
    def syncedScanDataAvailability(self):
        """ Enable or disable the event nodes in the tree widget
        if an event is saved in the events directory or not."""
        for event_name in self.events_dict:
            event = self.events_dict[event_name]['event']
            long_name = self.getCatalogHandler().get_long_name(event)

            if self.isEventSaved(event_name):
                item = self.findMarssquakeInTree(long_name)
                
                if item and item.isDisabled():
                    # Item is in the tree, but has just been processed. 
                    # Just enable it and set the check state to True.
                    logging.getLogger().info("[{}] Enabling a new the event: {}".format(
                        self.__class__.__name__, event_name))
                    item.setDisabled(False)
                    item.setCheckState(0, QtCore.Qt.Checked)

                    # Read the fitting results from the fitting output file.
                    # This is a new event and it doesn't exist in the internal
                    # data structure. 
                    self.syncedLoadFittingResults()

                    # Load the waveforms of the event
                    self.loadWaveforms(event_name)

                    # Update the spectra 
                    self.updateSpectra(event_name, recalculate=True)

                else:
                    # Item is already in the tree and not disabled.
                    # Don't do anything. 
                    pass     

            else:
                # If the event is not saved in the events directory,
                # then make its tree item disabled and unchecked.
                # This happens when user moves a saved event to another
                # directory or deletes it, or not processed yet.
                item = self.findMarssquakeInTree(long_name)
                
                if item and not item.isDisabled():
                    logging.getLogger().info("[{}] Disabling a new the event: {}".format(
                        self.__class__.__name__, event_name))
                    item.setDisabled(True)
                    item.setCheckState(0, QtCore.Qt.Unchecked)
                else: 
                    pass
                   