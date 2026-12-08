from ..base import BaseMediator

class EventControlPanelMediator(BaseMediator):
    def __init__(self, fitter=None):
        super().__init__(fitter)
        self.event_widget = None
        self.filter_widget = None
        self.seis_widget = None
        self.spect_control_widget = None

    def registerEventControlWidget(self, widget):
        self.event_widget = widget
        self.event_widget.registerEventMediator(self)

    def registerFilterWidget(self, widget):
        self.filter_widget = widget
        
    def registerSpectControlWidget(self, widget):
        self.spect_control_widget = widget

    def registerSeisWidget(self, widget):
        self.seis_widget = widget
        self.seis_widget.registerEventMediator(self)

    def registerColleagueWidgets(self, event_widget, filter_widget, seis_widget, spect_control_widget):
        """ Short-hand setter for sender and receiver """
        self.registerEventControlWidget(event_widget)
        self.registerFilterWidget(filter_widget)
        self.registerSeisWidget(seis_widget)
        self.registerSpectControlWidget(spect_control_widget)
 
    def handle_reset_dataset(self):
        data_type = self.event_widget.data_type
        data_type.currentIndexChanged.disconnect(self.event_widget.update_options)
        data_type.currentIndexChanged.disconnect(self.event_widget.handle_dataset_changed)

        data_type.setCurrentIndex(0)

        data_type.currentIndexChanged.connect(self.event_widget.update_options)
        data_type.currentIndexChanged.connect(self.event_widget.handle_dataset_changed)

    def handle_event_changed(self):
        """
        Method to set the window selection mode to manual when
        the ROIs are dragged. First disconnects all related signals
        from the ROIs, then sets the correct value and connects 
        back the signals 
        """
        options = [self.filter_widget.windows_default, 
                   self.filter_widget.windows_user, 
                   self.filter_widget.windows_from_catalog]
        
        # Disconnect the sigToggled from the filter widget
        for radio in options:
            radio.toggled.disconnect(self.filter_widget.update_options)

        # Adjust widgets for time windows. The catalog mode will be 
        # selected whenever event is loaded.
        self.filter_widget.windows_user.setChecked(False)
        self.filter_widget.windows_default.setChecked(False)
        self.filter_widget.windows_from_catalog.setChecked(True)

        for radio in options:
            radio.toggled.connect(self.filter_widget.update_options)

        # Update further if event has changed
        if self.event_widget.get_event_name() != \
            self.spect_control_widget.get_event_name():
            
            # Ask the fitter to swap the event  
            self.event_widget.fitter.swap_event(
                event_name=self.event_widget.get_event_name())
            
            # Clear manual windows each time an event changes
            self.seis_widget.spectral_windows['self'] = {}

            # Load the parameters from previously saved state
            self.spect_control_widget.load_parameters_from_file()
        

    def is_event_saved(self, event_name):
        return self.spect_control_widget.is_event_saved(event_name)
    