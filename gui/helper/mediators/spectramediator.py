from ..base import BaseMediator
import logging
import numpy as np
import obspy
import datetime as dt

def timeit(reftime):
    diff = dt.datetime.now() - reftime
    return "{:.2f} seconds".format(diff.total_seconds())

class SpectralControlPanelMediator(BaseMediator):
    def __init__(self, fitter=None):
        super().__init__(fitter)
        self.spectral_widget = None
        self.controlpanel_widget = None
        self.seis_widget = None
        self.event_control_panel = None

    def registerSpectralWidget(self, widget):
        self.spectral_widget = widget
        self.spectral_widget.registerMediator(self)

    def registerControlPanelWidget(self, widget):
        self.controlpanel_widget = widget
        self.controlpanel_widget.mediator = self

    def registerWaveformWidget(self, widget):
        self.seis_widget = widget
        self.seis_widget.registerSpectraMediator(self)

    def registerEventControlPanelWidget(self, event_control_panel):
        self.event_control_panel = event_control_panel

    def registerColleagueWidgets(self, spectral_widget, 
                                 control_panel_widget, 
                                 seis_widget, 
                                 event_control_panel):
        """ Short-hand setter for companion widgets """
        self.registerControlPanelWidget(control_panel_widget)
        self.registerSpectralWidget(spectral_widget)
        self.registerWaveformWidget(seis_widget)
        self.registerEventControlPanelWidget(event_control_panel)

    def handle_stop_offset_moved(self, source_widget):
        """ Triggered from the StoPPlotItem when user drags
        the offset InFiniteLine widget. The source widget for 
        this method is SpectraPlotWidget. """
         # Disconnect all signals both in the spectral control panel
        # and widget that triggered and action.
        self.controlpanel_widget.disconnectAllSignals()
        source_widget.disconnectAllSignals()

        # The y-position of the InfiniteLine
        new_value = source_widget.plot_items['offset'].value()

        # Get the S-to-P range from the control panel. This
        # is a tuple with three values, with the central one
        # being the true variable.
        old_range = self.controlpanel_widget.get_StoP_values()

        # Get the differences from the central value. We will
        # preserve the same range when the new value is assigned.
        minus = old_range[1] - old_range[0]
        plus = old_range[2] - old_range[1]

        # Update the fitting parameter pool
        param = self.controlpanel_widget.fitting_pool
        param.setValue(component=None, key=param.SPECTRA_StoP, 
                       value=new_value)
        param.setValue(component=None, key=param.SPECTRA_StoP_LOW, 
                       value=new_value - minus)
        param.setValue(component=None, key=param.SPECTRA_StoP_HIGH, 
                       value=new_value + plus)
        
        # Update the uncertainty widget
        uncer_widget = source_widget.plot_items['A0-uncertainty']
        uncer_widget.setRegion((new_value - minus, new_value + plus))

        # Update the control widgets with these new parameters
        self.controlpanel_widget.from_dict_to_widgets(
            param_dict=param.get_parameters(), component=None)
        
        # Trigger fitting handler. Data change requires 
        # fitting one more time.
        self.handle_spectral_fit_changed(
            update_all_components=True)
        
        # Now connect the signals back
        source_widget.connectAllSignals()
        self.controlpanel_widget.connectAllSignals()

    def handle_stop_offset_moving(self, source_widget):
        """ Triggered from the StoPPlotItem when user drags
        the offset InFiniteLine widget. The source widget for 
        this method is SpectraPlotWidget. """
        # The y-position of the InfiniteLine
        new_value = source_widget.plot_items['offset'].value()

        # Get the S-to-P range from the control panel. This
        # is a tuple with three values, with the central one
        # being the true variable.
        old_range = self.controlpanel_widget.get_StoP_values()

        # Get the differences from the central value. We will
        # preserve the same range when the new value is assigned.
        minus = old_range[1] - old_range[0]
        plus = old_range[2] - old_range[1]

        # Update the uncertainty widget
        uncer_widget = source_widget.plot_items['A0-uncertainty']
        uncer_widget.setRegion((new_value - minus, new_value + plus))

    def handle_frequency_ranges_changed(self, source_widget):
        """ 
        Triggered when user changes the frequency ranges from the 
        LinearRangeItems in the PlotWidgets. The source_widget for 
        this method is the SpectraPlotItem which triggered the drag 
        event.
        """
        # Disconnect all signals both in the spectral control panel
        # and widget that triggered and action.
        self.controlpanel_widget.disconnectAllSignals()
        source_widget.disconnectAllSignals()

        # New region spans
        left = source_widget.getLeftVSpanRange()
        right = source_widget.getRightVSpanRange()
        
        # Get the active component and current state of fitting
        # parameters
        component = self.controlpanel_widget.get_selected_component()
        param = self.controlpanel_widget.fitting_pool

        # Update the parameters depending on which widget caused the action
        if source_widget == self.spectral_widget.spectral_widgets['P1']:
            param.setValue(component, param.SPECTRA_FMIN_P, left[1])
            param.setValue(component, param.SPECTRA_FMAX_P, right[0])

        elif source_widget == self.spectral_widget.spectral_widgets['S1']:
            param.setValue(component, param.SPECTRA_FMIN_S, left[1])
            param.setValue(component, param.SPECTRA_FMAX_S, right[0])

        # Update the widgets with these new parameters
        self.controlpanel_widget.from_dict_to_widgets(
            param_dict=param.get_parameters(), component=component)

        # Tell the spectral plots to update themselves with 
        # these new parameters
        self.spectral_widget.update_frequency_ranges(param)

        # Trigger fitting handler. A data change requires 
        # fitting one more time.
        self.handle_spectral_fit_changed(
            update_all_components=False)

        # Check if the parameters are the same as the saved ones.
        # If not, warn the user via the "Save" button background
        # color (it turns red).
        self.controlpanel_widget.check_event_saved()

        # Now connect the signals back
        source_widget.connectAllSignals()
        self.controlpanel_widget.connectAllSignals()
        
    def handle_update_frequency_ranges(self):
        # Collect the fitting parameters from the widgets
        from_gui = self.controlpanel_widget.from_widgets_to_dict()
        param = self.controlpanel_widget.fitting_pool
        event_name = self.fitter.event.name
        component = self.controlpanel_widget.get_selected_component()

        param.event_name = event_name
        param.selected_component = component
        
        modified_at = str(obspy.UTCDateTime().now())
        param.fitting_param[param.LAST_MODIFIED] = modified_at
        param.set_value(component, param.LAST_MODIFIED, modified_at)
        param.fitting_param[param.INFO] = self.fitter.get_long_name()

        for key, value in from_gui.items():
            param.set_value(component, key, value)
                        
        new_windows = self.seis_widget.get_time_windows_utc()
        for key, value in new_windows.items():
            param.set_value(component=None, key=key, value=str(value))
        
        # Tell the spectral plots to update themselves with 
        # these new parameters
        self.spectral_widget.update_frequency_ranges(param)

    
    def handle_time_windows_changed(self, update_all_components=True):
        new_windows = self.seis_widget.get_time_windows_utc()
        
        self.fitter.calc_spectra(winlen_sec=20, detick_nfsamp=10, 
                                 time_windows=new_windows)
        
        param = self.controlpanel_widget.fitting_pool
        
        for key, value in new_windows.items():
            param.set_value(component=None, key=key, value=value)

        self.spectral_widget.update_spectra(
            self.controlpanel_widget.fitting_pool)
        
        # Trigger fitting handler. A possible data change requires 
        # fitting one more time for all components, if passed True 
        # from the waveform widget.
        self.handle_spectral_fit_changed(update_all_components)
        

    def handle_spectral_fit_changed(self, update_all_components=False):
        start_time = dt.datetime.now()
        
        # Collect the fitting parameters from the widgets
        from_gui = self.controlpanel_widget.from_widgets_to_dict()
        param = self.controlpanel_widget.fitting_pool
        event_name = self.fitter.event.name
        component = self.controlpanel_widget.get_selected_component()

        # Assert to check if we keep all parameters. The parameters should 
        # have been set earlier. This is only an internal check to make sure 
        # everything went smooth. The parameters are updated again below.
        for key, value in from_gui.items():
            if from_gui[key] != param.get_value(component, key):
                logging.getLogger().error(
                    "[{}] Assert failed. Parameters in memory and GUI differ". format(
                        self.__class__.__name__))
        
        param.event_name = event_name
        param.selected_component = component
        
        # modified_at = str(obspy.UTCDateTime().now())
        # param.fitting_param[param.LAST_MODIFIED] = modified_at
        # param.set_value(component, param.LAST_MODIFIED, modified_at)
        param.fitting_param[param.INFO] = self.fitter.get_long_name()

        # Update parameters
        for key, value in from_gui.items():
            param.set_value(component, key, value)

        # Update time windows
        new_windows = self.seis_widget.get_time_windows_utc()
        for key, value in new_windows.items():
            param.set_value(component=None, key=key, value=str(value))
        
        # Always perform fitting for the active component with   
        # the current fitting parameters
        results = self.fitter.fit(param)
        
        for tag in ['fit_fc', 'fit_log_tstar', 'fit_fc_sigma', 
                    'fit_log_tstar_sigma', 'fit_theta', 'tstart_best', 
                    'fc_best', 'A_24', 'logtstar_best', 'log_fc_best']:
            if tag in results[component]:
                param.set_value(component=None, key=tag, 
                                value=results[component][tag]) 
                    
        # Update fitting for all components only if required.
        if update_all_components:
            # Remove the current component. It is already updated.
            others = ['Z', 'N', 'E']
            others.remove(component)

            # Update other components
            for comp in others:
                results = self.fitter.fit_for_component(
                    fitting_parameters=param, component=comp)
        
        # Tell the spectral plots to update themselves with 
        # these new parameters
        dataset = self.event_control_panel.get_dataset_type()
        self.spectral_widget.update_spectra(param, dataset)
        self.spectral_widget.update_fitting(param, results)
        self.spectral_widget.h_over_v()

        # Handle high sps data
        _show_or_hide = self.controlpanel_widget.showHighSPS()
        self.handle_show_high_sps(_show_or_hide)

        # A summary of fitting parameters
        report = self.fitter.get_long_name() + "\n" 
        last_modified = param.get_value(None, param.LAST_MODIFIED)
        
        if last_modified:
            # Convert to datetime object
            last_modified = dt.datetime.strptime(
                last_modified, "%Y-%m-%dT%H:%M:%S.%fZ")
            
            # Now properly format to string
            report += "Last modified: {} UTC\n".format(
                last_modified.strftime("%Y-%m-%d %H:%M:%S"))
        else:
            report += "Last modified: n/a\n"

        # Append the waveform info to the report
        report += self.fitter.get_waveform_info()

        # Append the available phase picks
        report += "Available picks:\n" + \
            str(self.fitter.get_available_picks())

        # if 'distance' in results:
        #     report += "Distance: {:.1f} degrees\n".format(results['distance'])
        # else:
        #     report += "Distance: n/a\n"

        # if 'A_24' in results:
        #     report += "Amplitude 2.4Hz [EVENT]: {:.1f} dB\n".format(results['A_24'])
        # else:
        #     report += "Amplitude 2.4Hz [EVENT]: n/a\n"

        # if 'A_24_new' in results:
        #     report += "Amplitude 2.4Hz [NEW   ]: {:.1f} dB\n".format(results['A_24_new'])
        # else:
        #     report += "Amplitude 2.4Hz [NEW   ]: n/a\n"

        # report += "\n"

        # if 'A0' in results:
        #     report += "A0 [EVENT]: {:.1f} dB\n".format(results['A0'])
        # else:
        #     report += "A0 [EVENT]: n/a\n"
        
        # if param.get_value(component, param.SPECTRA_A0):
        #     report += "A0 [NEW   ]: {:.1f} dB\n".format(param.get_value(component, param.SPECTRA_A0))
        # else:
        #     report += "A0 [NEW   ]: n/a\n"

        self.controlpanel_widget.eventReport(report)

        logging.getLogger().debug(
            "[{}] GUI is ready. Total elapsed time is {}".format(
            self.__class__.__name__, timeit(start_time)))
        

    def handle_show_high_sps(self, show_high_sps):
        """ Called from the control panel widget when the user
        toggles the "Show high SPS" checkbox."""
        param = self.controlpanel_widget.fitting_pool
        self.spectral_widget.showHighSPSPlotItems(param, show_high_sps)
