# -*- coding: utf-8 -*-
"""
Module for the container class for widgets to manage
the spectral calculations. 

Authors: Savas Ceylan, ETH Zurich
"""
from PyQt5.QtWidgets import QVBoxLayout, QGroupBox, QPushButton, \
                            QRadioButton, QHBoxLayout, QCheckBox, \
                            QLineEdit, QComboBox, QLabel, QSpacerItem, QSizePolicy
from . import ControlPanel
import logging

class FilterControlPanel(ControlPanel):
    def __init__(self):
        super().__init__()
        # Mediator between this widget and the waveform widget
        self.mediator = None
        # self.spectra_mediator = None

        # Create the widgets for filter control panel
        self.apply_filter = QCheckBox('')
        self.apply_filter.setChecked(True)
        self.zero_phase = QCheckBox('')
        self.min_freq = QLineEdit('0.2')
        self.max_freq = QLineEdit('5.0')
        self.order = QComboBox()
        self.order.addItems(str(value) for value in range(2, 9))
        self.order.setCurrentIndex(2)
        self.windows_from_catalog = QRadioButton("From catalog")
        self.windows_default = QRadioButton("Default")
        self.windows_user = QRadioButton("Manual")
        # self.remember = QPushButton("Remember manual windows")

        self.windows_from_catalog.setChecked(True)
        self.min_freq.setMaximumWidth(200)
        self.max_freq.setMaximumWidth(200)
        self.zero_phase.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.order.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.apply_filter.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        # Set up layout for filter options/commands
        freq_layout = QHBoxLayout()
        freq_layout.setContentsMargins(0 ,0, 0, 0)
        freq_layout.addWidget(QLabel("Min/Max freq:"))
        freq_layout.addWidget(self.min_freq, stretch=1)
        freq_layout.addWidget(self.max_freq, stretch=1)
        freq_layout.addWidget(QLabel("Order:"))
        freq_layout.addWidget(self.order)
        freq_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Fixed))

        freq_layout.addWidget(QLabel("Zero-phase:"))
        freq_layout.addWidget(self.zero_phase)
        # freq_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Fixed))

        group_box = QGroupBox("Filter")
        group_box.setContentsMargins(0, 0, 0, 0)
        group_box.setLayout(freq_layout)

        filter_box = QGroupBox("")
        filter_box_layout = QHBoxLayout()
        filter_box.setContentsMargins(0, 0, 0, 0)
        filter_box_layout.setContentsMargins(0 ,0, 0, 0)
        filter_box_layout.addWidget(QLabel("Filter on/off:"))
        filter_box_layout.addWidget(self.apply_filter)
        filter_box.setLayout(filter_box_layout)

        # Layout for ROI options/commands
        win_box_layout = QHBoxLayout()
        win_box_layout.addWidget(self.windows_default)
        win_box_layout.addWidget(self.windows_from_catalog)
        win_box_layout.addWidget(self.windows_user)
        # win_box_layout.addWidget(self.remember)
        win_box = QGroupBox("Spectral windows")
        win_box.setContentsMargins(0, 0, 0, 0)
        win_box.setLayout(win_box_layout)
   
        # Set up the main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10 ,0, 0, 0)
        main_layout.addWidget(group_box)
        main_layout.addWidget(filter_box)
        main_layout.addWidget(win_box)
        main_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
        self.setLayout(main_layout)

    def connectAllSignals(self):
        super().connectAllSignals()
        
        self.min_freq.editingFinished.connect(self.update_options)
        self.max_freq.editingFinished.connect(self.update_options)
        self.min_freq.returnPressed.connect(self.update_options)
        self.max_freq.returnPressed.connect(self.update_options)
        self.order.currentIndexChanged.connect(self.update_options)
        self.zero_phase.stateChanged.connect(self.update_options)
        self.apply_filter.stateChanged.connect(self.update_options)
        # self.remember.clicked.connect(self.handle_remember_manual_windows)
        self.windows_default.toggled.connect(self.update_options)
        self.windows_from_catalog.toggled.connect(self.update_options)
        self.windows_user.toggled.connect(self.update_options)

    def disconnectAllSignals(self):
        super().disconnectAllSignals()
    
        self.min_freq.editingFinished.disconnect(self.update_options)
        self.max_freq.editingFinished.disconnect(self.update_options)
        self.min_freq.returnPressed.disconnect(self.update_options)
        self.max_freq.returnPressed.disconnect(self.update_options)
        self.order.currentIndexChanged.disconnect(self.update_options)
        self.zero_phase.stateChanged.disconnect(self.update_options)
        self.apply_filter.stateChanged.disconnect(self.update_options)
        self.windows_default.toggled.disconnect(self.update_options)
        self.windows_from_catalog.toggled.disconnect(self.update_options)
        self.windows_user.toggled.disconnect(self.update_options)

    # def handle_remember_manual_windows(self):
    #     self.mediator.handle_remember_manual_windows()
        
    # def registerSpectraMediator(self, mediator):
    #     self.spectra_mediator = mediator

    def get_min_freq(self):
        try:
            freq = float(self.min_freq.text())
        except ValueError:
            freq = None
        
        return freq

    def get_max_freq(self):
        try:
            freq = float(self.max_freq.text())
        except ValueError:
            freq = None
        
        return freq

    def get_filter_order(self):
        try:
            order = int(self.order.currentText())
        except ValueError:
            order = None
        
        return order
    
    def get_zero_phase(self):
        return bool(self.zero_phase.isChecked())
    
    def get_apply_filter(self):
        return bool(self.apply_filter.isChecked())
    
    def initialSetup(self):
        super().initialSetup()
    
        # First disconnect in case I called the method by mistake 
        # at some point.
        try:
            self.disconnectAllSignals()
        except:
            pass

        # Connect the signals
        self.connectAllSignals()


    def update_options(self):
        min_freq = self.get_min_freq()
        max_freq = self.get_max_freq()
        order = self.get_filter_order()
        zero_phase = self.get_zero_phase()
        apply_filter = self.get_apply_filter()
        use_default_windows = self.windows_default.isChecked()
        use_catalog_windows = self.windows_from_catalog.isChecked()
        use_manual_windows = self.windows_user.isChecked()

        # This check will make sure we are not updating anything more than 
        # once because both editingFinished and returnPressed are linked 
        # to this slot. Also, no need to update if values are not changed.
        # It may be the case that user just navigates with tab key.
        if min_freq != self.getParameters().filter_min_freq or \
                max_freq != self.getParameters().filter_max_freq or \
                order != self.getParameters().filter_order or \
                zero_phase != self.getParameters().filter_zero_phase or \
                apply_filter != self.getParameters().filter_apply or \
                use_default_windows != self.getParameters().use_default_windows or \
                use_catalog_windows != self.getParameters().use_catalog_windows or \
                use_manual_windows != self.getParameters().use_manual_windows:
            
            self.getParameters().filter_min_freq = min_freq
            self.getParameters().filter_max_freq = max_freq
            self.getParameters().filter_order = order
            self.getParameters().filter_zero_phase = zero_phase
            self.getParameters().filter_apply = apply_filter
            self.getParameters().use_default_windows = use_default_windows
            self.getParameters().use_manual_windows = use_manual_windows
            self.getParameters().use_catalog_windows = use_catalog_windows

            logging.getLogger().info(
                "[{}] Notifying waveforms about the changes: ".format(
                    self.__class__.__name__))
                
            self.notifyObservers()
