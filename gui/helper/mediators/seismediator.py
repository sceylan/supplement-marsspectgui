# -*- coding: utf-8 -*-
"""
The mediator class to manage the interaction between the 
seis (waveform) widget and the filter control panel widgets.
"""

from ..base import BaseMediator

class WaveformFilterWidgetMediator(BaseMediator):
    def __init__(self, fitter=None):
        super().__init__(fitter)
        self.seis_widget = None
        self.filter_widget = None

    def registerWaveformWidget(self, widget):
        self.seis_widget = widget
        self.seis_widget.mediator = self

    def registerFilterWidget(self, widget):
        self.filter_widget = widget
        self.filter_widget.mediator = self

    def registerColleagueWidgets(self, seis_widget, filter_widget):
        """ Short-hand setter for sender and receiver """
        self.registerWaveformWidget(seis_widget)
        self.registerFilterWidget(filter_widget)
 
    def handle_remember_manual_windows(self):
        """
        Method to handle when ROI positions in the waveform widget
        are assigned to manual mode.
        """
        options = [self.filter_widget.windows_default, 
                   self.filter_widget.windows_user, 
                   self.filter_widget.windows_from_catalog]
        
        # Disconnect the toggled signal 
        for radio in options:
            radio.toggled.disconnect(self.filter_widget.update_options)

        # Make the manual option selected
        self.filter_widget.windows_user.setChecked(True)
        self.filter_widget.windows_default.setChecked(False)
        self.filter_widget.windows_from_catalog.setChecked(False)

        # Connect the toggled signal back
        for radio in options:
            radio.toggled.connect(self.filter_widget.update_options)

        