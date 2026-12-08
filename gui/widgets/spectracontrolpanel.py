# -*- coding: utf-8 -*-
"""
Authors: 
Savas Ceylan, ETH Zurich

Description:
A container PyQt widget for managing the control parameters
of spectral fitting.
"""
import logging
from PyQt5.QtWidgets import QComboBox, QVBoxLayout, QGroupBox, \
                            QFormLayout, QPushButton, QCheckBox, \
                            QHBoxLayout, QPlainTextEdit, QGridLayout, QLabel, QSpacerItem, QSizePolicy
from . import QSliderWithEdit, QRangeSliderWithEdit, QBoundSliderWithEdit
from PyQt5.QtWidgets import QFrame
from . import ControlPanel
import copy
import json
from gui.datapool.fittingparam import FittingParameterPool as fpool

class SpectraControlPanel(ControlPanel):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.mediator = None
        # self.spectra_mediator = None

        # The parameters that are read from a previously saved
        # state or from the defaults. We need this in case user 
        # needs to return the initial stage with the "Reset fitting" 
        # button. 
        self.initial_fitting_pool = None
        self.default_fitting_pool = None
        
        # Create widgets
        self.logging_widget = QPlainTextEdit("")
        self.logging_widget.setReadOnly(True)

        self.reset_spect_param = QPushButton("Reset fitting")
        self.save_fitting = QPushButton("Save")
        self.clone_frequencies = QPushButton("Copy ranges to all")
        self.clone_frequencies.clicked.connect(self.handle_copy_parameters)

        self.component = QComboBox()
        self.component.addItems(['Z', 'N', 'E'])        
                
        self.high_sps = QCheckBox('')

        self.clone_from = QComboBox()
        self.clone_from.addItems(['Z', 'N', 'E'])        
        self.clone_now = QPushButton("Clone")

        self.amplification = QSliderWithEdit()
        self.amplification.set_multiplier(10)
        self.amplification.setRange(0, 100)

        self.A0 = QBoundSliderWithEdit()
        self.A0.setRange(-235, -140)
        self.A0.setUncertaintyRange(-20, 20)
        self.A0.setPrecision(1)
        
        # Corner frequency. This widget is in log scale.
        self.corner_freq = QBoundSliderWithEdit()
        self.corner_freq.setScale('log')
        self.corner_freq.setPrecision(4)
        self.corner_freq.setRange(0.1, 15.)
        self.corner_freq.setUncertaintyRange(-2, 2)
                
        self.StoP = QBoundSliderWithEdit()
        self.StoP.setRange(-10, 30)
        self.StoP.setUncertaintyRange(-5, 5)
        self.StoP.setPrecision(1)
        
        # t* is in log scale
        self.tstar = QBoundSliderWithEdit()
        self.tstar.setScale('log')
        self.tstar.setPrecision(4)
        self.tstar.setRange(0.001, 1.5)
        self.tstar.setUncertaintyRange(-2, 2)
        
        self.f0 = QSliderWithEdit()
        self.f0.set_multiplier(1000)
        self.f0.setRange(1.9, 3.1)

        self.omega = QSliderWithEdit()
        self.omega.set_multiplier(10)
        self.omega.setRange(1, 4)

        self.slope = QSliderWithEdit()
        self.slope.set_multiplier(100)
        self.slope.setRange(0, 1)

        self.spect_width = QSliderWithEdit()
        self.spect_width.setRange(0.02, 0.5)

        self.fit_range_P = QRangeSliderWithEdit()
        self.fit_range_P.setRange(0.025, 35.)

        self.fit_range_S = QRangeSliderWithEdit()
        self.fit_range_S.setRange(0.025, 35.)
        
        layout = QGridLayout()
        
        freq_layout = QFormLayout()
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.component)
        button_layout.addWidget(self.reset_spect_param)
        button_layout.addWidget(self.save_fitting)
        freq_layout.addRow("Component:", button_layout)
        freq_layout.addRow("P-phase range:", self.fit_range_P)
        freq_layout.addRow("S-phase range:", self.fit_range_S)

        button_layout2 = QHBoxLayout()
        button_layout2.addWidget(self.high_sps)
        button_layout2.addWidget(self.clone_frequencies)
        freq_layout.addRow("Show high SPS:", button_layout2)
        layout.addLayout(freq_layout, 0, 0, 1, 2)

        rangelayout = QVBoxLayout()
        rangelayout.setContentsMargins(0, 0, 0, 0)
        _labels = ['t*:', 'S/P ratio:', 'fc:', 'A0:']
        _widgets = [self.tstar, self.StoP, self.corner_freq, self.A0]

        for _label, _widget in zip(_labels, _widgets):
            _widget.setLabel(_label)
            _box = QFrame()
            _box.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
            _box.setLineWidth(2)
            _box.setMidLineWidth(3)
            # _box.setContentsMargins(0, 0, 0, 0)

            _box_layout = QVBoxLayout()
            # _box_layout.setContentsMargins(1, 1, 1, 1)
            _box_layout.addWidget(_widget)
            _box.setLayout(_box_layout)
            rangelayout.addWidget(_box)
                
        form_layout = QFormLayout()
        form_layout.addRow("w-exponent:", self.omega)
        form_layout.addRow("Slope:", self.slope)
        form_layout.addRow("f0 (2.4Hz):", self.f0)
        form_layout.addRow("2.4Hz ampl.:", self.amplification)
        form_layout.addRow("Spect width:", self.spect_width)
        
        # control_box = QGroupBox()
        # control_box.setLayout(sublayout)
        layout.addLayout(rangelayout, 1, 0, 1, 2)
        layout.addLayout(form_layout, 2, 0, 1, 2)
        layout.addWidget(self.logging_widget, 3, 0, 1, 2)

        # Set up main layout
        group_box = QGroupBox("Spectral fitting")
        group_box.setLayout(layout)
        main_layout = QVBoxLayout()
        main_layout.addWidget(group_box)
        self.setLayout(main_layout)

    def eventReport(self, text):
        self.logging_widget.clear()
        self.logging_widget.setPlainText(text)

    def set_initial_fitting_parameters(self, parameters):
        self.initial_fitting_pool = copy.deepcopy(parameters)

    def set_default_fitting_parameters(self, parameters):
        self.default_fitting_pool = parameters

    def registerHandler(self, handler):
        return super().registerHandler(handler)
        
    def handle_copy_parameters(self):
        """ Take the frequency ranges from the active component and
        copy them to all components """
        # Get the active component
        active_component = self.get_selected_component()

        # Get the parameters from the active component
        active_parameters = self.fitting_pool.get_parameters()[active_component]

        # Disconnect all signals to avoid signal feedback loop
        self.disconnectAllSignals()

        # Set the parameters to all components
        for component in ['Z', 'N', 'E']:
            for key in [fpool.SPECTRA_FMIN_P, fpool.SPECTRA_FMAX_P,
                        fpool.SPECTRA_FMIN_S, fpool.SPECTRA_FMAX_S]:
                self.fitting_pool.set_value(component, key, active_parameters[key])

        # Update the widgets
        self.from_dict_to_widgets(
            self.fitting_pool.get_parameters(), active_component)

        # Update the calculations and other widgets
        self.update_options()

        # Connect all signals back
        self.connectAllSignals()

    def from_dict_to_widgets(self, param_dict, component):
        """ Fill in the widgets from the parameters """
        # These values are tuples with a min/max range, as well as the central
        # (actual) value. They are stored at the event level.
        _a0_values = (param_dict[fpool.SPECTRA_A0_LOW], 
                      param_dict[fpool.SPECTRA_A0],
                      param_dict[fpool.SPECTRA_A0_HIGH])
        self.A0.setValue(_a0_values)

        _fc_values = (param_dict[fpool.SPECTRA_CORNER_FREQ_LOW], 
                      param_dict[fpool.SPECTRA_CORNER_FREQ],
                      param_dict[fpool.SPECTRA_CORNER_FREQ_HIGH])
        self.corner_freq.setValue(_fc_values)

        _sp_values = (param_dict[fpool.SPECTRA_StoP_LOW], 
                      param_dict[fpool.SPECTRA_StoP],
                      param_dict[fpool.SPECTRA_StoP_HIGH])
        self.StoP.setValue(_sp_values)

        _tstar_values = (param_dict[fpool.SPECTRA_TSTAR_LOW], 
                         param_dict[fpool.SPECTRA_TSTAR],
                         param_dict[fpool.SPECTRA_TSTAR_HIGH])
        self.tstar.setValue(_tstar_values)

        # These are at the event level, and they can be set
        # with a single floating point value (no range).
        self.f0.setValue(param_dict[fpool.SPECTRA_F0])
        self.amplification.setValue(param_dict[fpool.SPECTRA_AMPL])
        self.spect_width.setValue(param_dict[fpool.SPECTRA_WIDTH])
        self.slope.setValue(param_dict[fpool.SPECTRA_SLOPE])
        self.omega.setValue(param_dict[fpool.SPECTRA_OMEGA])

        # Spectral ranges come from component level. setValue expects 
        # min/max values.
        if component and component in param_dict:
            self.fit_range_P.setValue(
                param_dict[component][fpool.SPECTRA_FMIN_P], 
                param_dict[component][fpool.SPECTRA_FMAX_P])
            self.fit_range_S.setValue(
                param_dict[component][fpool.SPECTRA_FMIN_S], 
                param_dict[component][fpool.SPECTRA_FMAX_S])
            
    def from_widgets_to_dict(self):
        """ Fill in the parameters with the values from the widgets """
        return {"cornerfrequency": float(self.corner_freq.value()[1]), 
                "cornerfreq-low": float(self.corner_freq.value()[0]),
                "cornerfreq-high": float(self.corner_freq.value()[2]), 
                
                "A0": float(self.A0.value()[1]), 
                "A0-low": float(self.A0.value()[0]), 
                "A0-high": float(self.A0.value()[2]), 

                "StoPratio": float(self.StoP.value()[1]), 
                "StoP-low": float(self.StoP.value()[0]), 
                "StoP-high": float(self.StoP.value()[2]), 

                "tstar": float(self.tstar.value()[1]),
                "tstar-low": float(self.tstar.value()[0]),
                "tstar-high": float(self.tstar.value()[2]),

                "amplification": float(self.amplification.value()), 
                "spectralwidth": float(self.spect_width.value()), 
                "f0": float(self.f0.value()), 
                "fmaxP": float(self.fit_range_P.value()[1]),
                "fminP": float(self.fit_range_P.value()[0]), 
                "fmaxS": float(self.fit_range_S.value()[1]), 
                "fminS": float(self.fit_range_S.value()[0]),
                "slope": float(self.slope.value()),
                "omega": float(self.omega.value())}
        
    def get_StoP_values(self):
        return self.StoP.value()
    
    def get_defaults_for_event(self, event_type):
        """ 
        Get the default values from the configuration file 
        """
        profiles = self.config['fitting-defaults']['event-settings'].split(',')
        if not isinstance(profiles, list):
            logging.getLogger().error(
                "[{}] Could not parse defaults from the configuration."
                " Continue with hard-coded setup".format(
                    self.__class__.__name__))
            return None

        else:
            for profile in profiles:
                preset = profile.split(':')

                # Check for event type
                if event_type == preset[0].strip():
                    return copy.deepcopy(
                        self.config['fitting-defaults'][preset[1].strip()])
        
        logging.getLogger().error(
            "[{}] Could not find defaults in the configuration."
            " Continue with hard-coded setup".format(
                self.__class__.__name__))
        
        return None

    def initialSetup(self):
        """ The very initial setup for this widget. This method exists 
        in all widgets."""
        super().initialSetup()
    
        # Temporarily disconnect all signals. Use a try block because
        # probably they are not connected already, unless I linked them
        # somewhere else.
        try:
            self.disconnectAllSignals()
        except:
            pass
                
        # Fill widgets with the default values. 
        defaults = self.get_defaults_for_event(self.fitter.get_event_type())
        defaults['omega'] = 2.0
        
        if defaults:
            self.fitting_pool.set_parameters(defaults)
            
            # The defaults do not have any component level parameters, 
            # so skip it with component=None
            self.from_dict_to_widgets(param_dict=defaults, component=None)
        
        # Now load from previsouly saved file
        self.load_parameters_from_file()

        # Now connect back all the signals
        self.connectAllSignals()

   
    def get_event_name(self):
        return self.fitter.get_event_name()
    
    def handle_clone_parameters(self):
        """ Signal handler when the clone button is clicked """
        # Get the source component users want to clone 
        # parameters from 
        which_component = self.clone_from.currentText()

        # Same component. No need to clone.
        if which_component != self.get_selected_component():
            # Get the source component's parameters
            from_source = self.fitting_pool.get_parameters()
            
            # Set them to thsi component
            self.fitting_pool.set_param_for_component(
                self.get_selected_component(), from_source)

            # Update widgets for data display
            self.from_dict_to_widgets(from_source, self.get_selected_component())

            # Update the calculations and other widgets
            self.update_options()

            logging.getLogger().warning(
                "[{}] Cloned from {}. Previous parameters are overwritten".format(
                    self.__class__.__name__, which_component))
        else:
            logging.getLogger().warning(
                "[{}] Clone skipped. The components are the same".format(
                    self.__class__.__name__))

    def get_selected_component(self):
        return self.component.currentText()

    def handle_reset_fitting(self):
        """
        Simply load the parameters from the file again when 
        the reset button is clicked and force an update. 
        """
        logging.getLogger().warning(
            "[{}] Loading the event from last saved state.".format(
                self.__class__.__name__))
        
        # Load from the last saved state
        self.load_parameters_from_file()

        # Update GUI and fitting
        self.update_options()

    def connectAllSignals(self):
        """ Connect all signals to all widgets. Usually used in 
        conjunction with the disconnectAllSignals method"""
        super().connectAllSignals()

        self.save_fitting.clicked.connect(self.handle_save_button_clicked)
        self.reset_spect_param.clicked.connect(self.handle_reset_fitting)

        self.component.currentIndexChanged.connect(self.handle_component_changed)
        self.component.currentIndexChanged.connect(self.update_options)
        
        self.high_sps.stateChanged.connect(self.handle_show_high_sps)
        self.fit_range_P.sliderMoved.connect(self.handle_slider_moved)
        self.fit_range_S.sliderMoved.connect(self.handle_slider_moved)
        self.fit_range_P.sliderReleased.connect(self.update_options)
        self.fit_range_S.sliderReleased.connect(self.update_options)
        
        self.StoP.sliderReleased.connect(self.update_options)
        self.tstar.sliderReleased.connect(self.update_options)
        self.f0.sliderReleased.connect(self.update_options)
        self.A0.sliderReleased.connect(self.update_options)
        self.corner_freq.sliderReleased.connect(self.update_options)
        self.amplification.sliderReleased.connect(self.update_options)
        self.spect_width.sliderReleased.connect(self.update_options)
        self.slope.sliderReleased.connect(self.update_options)
        self.omega.sliderReleased.connect(self.update_options)

    def disconnectAllSignals(self):
        """ Used to disconnect all signals before taking widget 
        actions programmatically. Otherwise, some widgets may trigger
        signals which might create signal feedback loop """
        super().disconnectAllSignals()

        try:
            self.save_fitting.clicked.disconnect(self.handle_save_button_clicked)
            self.reset_spect_param.clicked.disconnect(self.handle_reset_fitting)

            self.component.currentIndexChanged.disconnect(self.handle_component_changed)
            self.component.currentIndexChanged.disconnect(self.update_options)

            self.high_sps.stateChanged.disconnect(self.handle_show_high_sps)
            self.fit_range_P.sliderMoved.disconnect(self.handle_slider_moved)
            self.fit_range_S.sliderMoved.disconnect(self.handle_slider_moved)
            self.fit_range_P.sliderReleased.disconnect(self.update_options)
            self.fit_range_S.sliderReleased.disconnect(self.update_options)
            
            self.StoP.sliderReleased.disconnect(self.update_options)
            self.tstar.sliderReleased.disconnect(self.update_options)
            self.f0.sliderReleased.disconnect(self.update_options)
            self.A0.sliderReleased.disconnect(self.update_options)
            self.corner_freq.sliderReleased.disconnect(self.update_options)
            self.amplification.sliderReleased.disconnect(self.update_options)
            self.spect_width.sliderReleased.disconnect(self.update_options)
            self.slope.sliderReleased.disconnect(self.update_options)
            self.omega.sliderReleased.disconnect(self.update_options)
        except:
            pass
        
    def showHighSPS(self):
        """ Returns the value of the high_sps checkbox. 
        True is user has clicked on it to show the high 
        SPS spectra in the spectral plot widgets """
        return bool(self.high_sps.isChecked())
    
    def handle_show_high_sps(self):
        """ Takes crea of showing/hiding the spectra for high SPS data
        when the checkbox is toggled. """
        show_high_sps = bool(self.high_sps.isChecked())
        self.mediator.handle_show_high_sps(show_high_sps)

    def handle_slider_moved(self):
        self.mediator.handle_update_frequency_ranges()
        self.check_event_saved()
    
    def handle_save_button_clicked(self):
        self.handler.save_fitting_parameters(
            self.config, self.fitting_pool)
        self.check_event_saved()

    def load_parameters_from_file(self):
        """ Load the previously saved file and fill the widgets """
        # Disconnect all signals first to avoid signal feedback loop
        self.disconnectAllSignals()
        
        # Ask the handler to pass the parameters from the file.
        # The handler is in spectcontrolhandler, HandlerSpectraControlPanel 
        # class. Setting the event name is important because the handler
        # needs to know which event to load.
        self.fitting_pool.event_name = self.fitter.get_event_name()
        self.handler.load_parameters_from_file(
            self.config, self.fitting_pool)
        
        # Fill the widgets for the active component
        component = self.get_selected_component()
        parameters = self.fitting_pool.get_parameters()
        print(parameters)
        
        # Specifically check for the omega exponent parameter
        if fpool.SPECTRA_OMEGA not in parameters:
            print("Setting omega to 2.0")
            parameters[fpool.SPECTRA_OMEGA] = 2.0
        else:
            if parameters[fpool.SPECTRA_OMEGA] == 0 or \
                parameters[fpool.SPECTRA_OMEGA] is None:
                print("Setting omega to 2.0")
                parameters[fpool.SPECTRA_OMEGA] = 2.0

        # Fill the widgets with the parameters
        self.from_dict_to_widgets(parameters, component)            

        # Connect all the widget signals back
        self.connectAllSignals()

    def handle_component_changed(self):
        """" Update widgets with parameters """
        component = self.get_selected_component()
        parameters = self.fitting_pool.get_parameters()

        # Specifically check for the omega exponent parameter
        if self.fitting_pool.SPECTRA_OMEGA not in parameters:
            print("Setting omega to 2.0")
            parameters[fpool.SPECTRA_OMEGA] = 2.0

        self.from_dict_to_widgets(parameters, component)
        
    def update_options(self):
        component = self.get_selected_component()
        self.fitting_pool.selected_component = component

        # At every trigger, update the parameters from widgets
        self.fitting_pool.set_parameters(self.from_widgets_to_dict())

        # Let the mediator know about the changes.
        self.mediator.handle_spectral_fit_changed(
            update_all_components=True)
        
        self.check_event_saved()

    def is_event_saved(self, event_name):
        """ Returns True if the event is saved """
        with open(self.config['fitting-output-file'], 'r', encoding='utf-8') as fitting_file:
            info_on_file = json.load(fitting_file)
                    
            # This is an unsaved event if the event name is not in the file. 
            # Return False without further checking.
            if event_name not in info_on_file:
                return False
            
            # This is a saved event. Check if the parameters are the same
            event_on_file = info_on_file[event_name]

            # Get the event information on the file and from the GUI.
            # The floating numbers from GUI need to be rounded. Otherwise, 
            # the comparison will almost always fail due to the fact that 
            # floating point numbers cannot be represented exactly. 
            event_on_file = self.fitting_pool._createPool(event_on_file)
            event_on_gui = self.fitting_pool.round_parameters()

            logging.getLogger().warning(
                "[{}] Comparing event {} on file and on GUI".format(
                    self.__class__.__name__, event_name))
            if event_on_file == event_on_gui:
                return True
            else:
                return False
            
    def check_event_saved(self):
        if not self.is_event_saved(self.get_event_name()):
            self.save_fitting.setStyleSheet("background-color: red")
        else:
            self.save_fitting.setStyleSheet("background-color: lightgreen")
