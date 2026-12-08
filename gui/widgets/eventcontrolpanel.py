# -*- coding: utf-8 -*-
"""
Module for the container class for widgets to manage
event selection, event name/type filtering etc. 

Authors: Savas Ceylan, ETH Zurich
"""
import logging
from PyQt5.QtWidgets import QComboBox, QToolButton, QGridLayout, \
                            QVBoxLayout, QGroupBox, QFormLayout, \
                            QPushButton, QCompleter, QMenu, QCheckBox, \
                            QWidgetAction
from PyQt5 import QtGui, QtCore
import json
from . import ControlPanel
from ..datapool import WaveformParameterPool


class EventControlPanel(ControlPanel):
    """ 
    This class provides basic widgets to control the catalog 
    content that is visible in the GUI, including filtering 
    event types and qualities, which are already loaded in the GUI.
    """
    def __init__(self, config=None):
        super().__init__()
        # The communication mediator, of type EventControlPanelMediator 
        self.event_mediator = None

        # Configuration parameters
        self.config = config

        # Create an editable combobox for event selection and 
        # change the default completer from InlineCompletion 
        # to PopupCompletion
        self.event_name = QComboBox()
        self.event_name.setEditable(True)
        self.event_name.setInsertPolicy(QComboBox.NoInsert)
        self.event_name.completer().setCompletionMode(QCompleter.PopupCompletion)
        self.event_name.setToolTip("RED: Not fitted before\n"
                                   "BLUE: Fitted but not by the GUI\n"
                                   "BLACK: Fitted")
        # Another combobox for the data type to be used
        self.data_type = QComboBox()
        self.data_type.addItems([WaveformParameterPool.DATASET_NATIVE, 
                                 WaveformParameterPool.DATASET_DENOISED, 
                                 WaveformParameterPool.DATASET_DEGLITCHED])

        # dict to store the widgets inserted into the event_name 
        # combobox by default to filter them at a later stage
        self.events_to_list = {'type': {}, 'quality': {}}

        # Create the event type criteria option for query
        options_layout = QGridLayout()
        
        toolbutton = QToolButton(self)
        toolbutton.setText('Event types ')
        toolmenu = QMenu(self)
        for i, _type in enumerate(['WB', 'BB', 'LF', 'HF', 'VF', '24']):
            checkbox = QCheckBox(_type, toolmenu);
            checkbox.setChecked(True)
            checkableAction = QWidgetAction(toolmenu);
            checkableAction.setDefaultWidget(checkbox);
            toolmenu.addAction(checkableAction);
            self.events_to_list['type'][_type] = checkbox
        
        toolbutton.setMenu(toolmenu)
        toolmenu.setStyleSheet("QMenu QCheckBox::indicator { margin-left: 5px; }")
        toolbutton.setStyleSheet("QToolButton QCheckBox::indicator { margin-left: 5px; }")
        toolbutton.setPopupMode(QToolButton.InstantPopup)
        options_layout.addWidget(toolbutton, 0, 0)

        # Same as above with event type criteria: This time for event type
        toolbutton = QToolButton(self)
        toolbutton.setText('Quality')
        toolmenu = QMenu(self)
        for i, _type in enumerate(['QA', 'QB', 'QC', 'QD']):
            checkbox = QCheckBox(_type, toolmenu);
            checkbox.setChecked(True)
            checkableAction = QWidgetAction(toolmenu);
            checkableAction.setDefaultWidget(checkbox);
            toolmenu.addAction(checkableAction);
            self.events_to_list['quality'][_type] = checkbox
        
        toolbutton.setMenu(toolmenu)
        toolmenu.setStyleSheet("QMenu QCheckBox::indicator { margin-left: 5px; }")
        toolbutton.setStyleSheet("QToolButton QCheckBox::indicator { margin-left: 5px; }")
        toolbutton.setPopupMode(QToolButton.InstantPopup)
        options_layout.addWidget(toolbutton, 0, 1)
        
        # Button to allow query (filter in the existing pool of events)
        self.query_button = QPushButton('Query')
        options_layout.addWidget(self.query_button, 0, 2)
       
        # Put all widgets together
        layout = QFormLayout()
        layout.addRow("Show ", options_layout)
        layout.addRow("Event name:", self.event_name)
        layout.addRow("Waveform set:", self.data_type)
        group_box = QGroupBox("General")
        group_box.setLayout(layout)

        # Set up main layout
        main_layout = QVBoxLayout()
        main_layout.addWidget(group_box)
        self.setLayout(main_layout)

    def registerEventMediator(self, mediator):
        self.event_mediator = mediator
        
    def connectAllSignals(self):
        super().connectAllSignals()
        
        self.event_name.currentIndexChanged.connect(self.update_options)
        self.event_name.currentIndexChanged.connect(self.handle_event_name_changed)
        self.data_type.currentIndexChanged.connect(self.update_options)
        self.data_type.currentIndexChanged.connect(self.handle_dataset_changed)
        self.query_button.clicked.connect(self.getHandler().button_query_catalog)

        
    def disconnectAllSignals(self):
        super().disconnectAllSignals()
        
        self.event_name.currentIndexChanged.disconnect(self.update_options)
        self.event_name.currentIndexChanged.disconnect(self.handle_event_name_changed)
        self.data_type.currentIndexChanged.disconnect(self.update_options)
        self.data_type.currentIndexChanged.disconnect(self.handle_dataset_changed)
        self.query_button.clicked.disconnect(self.getHandler().button_query_catalog)

    def _load_saved_state(self):
        with open(self.config['fitting-output-file'], 'r', encoding='utf-8') as fitting_file:
            info_on_file = json.load(fitting_file)
            return info_on_file

    def initialSetup(self):
        super().initialSetup()
    
        # Widgets are being updated currently. Temporarily disconnect 
        # all signals 
        try:
            self.disconnectAllSignals()
        except:
            logging.getLogger().warning(
                "[{}] Signals could not be disconnected".format(
                    self.__class__.__name__))
            
        _file_content = self._load_saved_state()

        # Fill the event names in the combobox instance. The text
        # includes quality and event type as well, while itemData
        # will be only the event name.
        for _name in self.getFitter().get_long_event_names():
            self.event_name.addItem(_name, userData=_name[0:6])

            if _file_content: 
                # This event is not saved before. Mark it with red 
                if _name[0:6] not in _file_content:
                    self.event_name.setItemData(
                        self.event_name.count()-1, QtGui.QColor(200, 0, 0), 
                        QtCore.Qt.TextColorRole)
                elif _file_content[_name[0:6]]['last modified'] == None or \
                    _file_content[_name[0:6]]['last modified'] == '':
                    self.event_name.setItemData(
                        self.event_name.count()-1, QtGui.QColor(0, 0, 200), 
                        QtCore.Qt.TextColorRole)
                
        # Now connect back all the signals
        self.connectAllSignals()

    def get_event_name(self):
        return self.event_name.itemData(self.event_name.currentIndex())

    def get_dataset_type(self):
        return self.data_type.itemText(self.data_type.currentIndex())

    def handle_dataset_changed(self):
        logging.getLogger().info("[{}] Switching to {} data.".format(
            self.__class__.__name__, self.get_dataset_type()))

    def handle_event_name_changed(self):
        logging.getLogger().info("[{}] New event selected: {}".format(
            self.__class__.__name__, self.get_event_name()))

    def update_options(self):
        self.parameters.event_name = self.get_event_name()
        self.parameters.dataset = self.get_dataset_type()
        self.fitting_pool.event_name = self.get_event_name()
        
        self.event_mediator.handle_event_changed()
        
        # Notify the waveform widget to update the waveforms.
        # This will also trigger some other widgets to update
        # for spectral fitting. 
        self.notifyObservers()
