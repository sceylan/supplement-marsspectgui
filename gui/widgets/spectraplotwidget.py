# -*- coding: utf-8 -*-
"""
Module for managing the widgets for spectral fitting parameters. 

Authors: Savas Ceylan, ETH Zurich
"""
import logging
import numpy as np
import itertools
from PyQt5 import QtCore
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QVBoxLayout, QWidget, QGridLayout, QSplitter
from .widgetcore.spectraplotitem import SpectralPlotItemWidget
from .widgetcore.stopplotitem import StoPPlotItemWidget
from .widgetcore.spectrameshitem import SpectralMeshItemWidget

class Syncronizer(QTimer):
    def __init__(self, master, parent=None):
        super().__init__(parent)
        self.master = master
        self._sync_list = []

    def add(self, method):
        self._sync_list.append(method)

    def start(self, msec_interval=50):
        self.timeout.connect(self._sync)
        self.setInterval(msec_interval)
        super().start()

    def _sync(self):
        for key in ['manual-fit', 'best-fit', 'noise', 'phase', 
                    'noise-high', 'phase-high']:
            is_visible = self.master.isCurveVisible(key)
            for method in self._sync_list:
                method(key, is_visible)

class SpectraPlotWidget(QWidget):
    def __init__(self):
        super().__init__()
        # Dict to store individual widgets for spectral fitting
        self.spectral_widgets = {}

        self.mediator = None
        self.fitter = None
        
        # Below is for the bottom panel for spectra etc. 
        # Bottom panel will also include another vertical splitter
        # to allow hiding/viewing additonal spectral components.
        spec_splitter = QSplitter(QtCore.Qt.Horizontal)
        spec_splitter.setStyleSheet("""QSplitter::handle {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0, stop:0 lightgray, stop:1 gray);
                border: 0px solid gray;
            }""")
        
        # The main component (Z/N/E) of interest will be on the 
        # left-hand side with four panels for spectral fitting. 
        grid_layout_l = QGridLayout()

        # The individual panels for the components we are interested in.
        p_spectra_comp1 = SpectralPlotItemWidget(
            "P spectrum", name="Pcomp1", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        s_spectra_comp1 = SpectralPlotItemWidget(
            "S spectrum", name="Scomp1", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        s_to_p_ratio = StoPPlotItemWidget(
            "S/P, H/V", name="StoP", xlabel="Frequency [Hz]", ylabel='P/S [dB]')
        tstar_fc = SpectralMeshItemWidget(
            "t* vs fc", name="t*-fc misfit", xlabel="f<sub>c</sub> [Hz]", ylabel='t* [s]')
        p_spectra_comp2 = SpectralPlotItemWidget(
            "P spectrum-Comp2", name="Pcomp2", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        s_spectra_comp2 = SpectralPlotItemWidget(
            "S spectrum-Comp2", name="Scomp2", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        p_spectra_comp3 = SpectralPlotItemWidget(
            "P spectrum-Comp3", name="Pcomp3", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        s_spectra_comp3 = SpectralPlotItemWidget(
            "S spectrum-Comp3", name="Scomp3", xlabel="Frequency [Hz]", ylabel='Disp. PSD [dB]')
        
        grid_layout_l.addWidget(p_spectra_comp1, 0, 0)
        grid_layout_l.addWidget(s_spectra_comp1, 0, 1)
        grid_layout_l.addWidget(tstar_fc, 1, 0)
        grid_layout_l.addWidget(s_to_p_ratio, 1, 1)

        # Layout the component panels in a single widget and add them.
        l_panel = QWidget()
        l_panel.setStyleSheet("background-color:white;")
        l_panel.setLayout(grid_layout_l)
        spec_splitter.addWidget(l_panel)

        # Now the same for the right hand side. These are the other two 
        # components for comparison
        grid_layout_r = QGridLayout()
        grid_layout_r.addWidget(p_spectra_comp2, 0, 0)
        grid_layout_r.addWidget(s_spectra_comp2, 0, 1)
        grid_layout_r.addWidget(p_spectra_comp3, 1, 0)
        grid_layout_r.addWidget(s_spectra_comp3, 1, 1)

        r_panel = QWidget()
        r_panel.setStyleSheet("background-color:white;")
        r_panel.setLayout(grid_layout_r)
        spec_splitter.addWidget(r_panel)
        spec_splitter.setSizes([400, 400])

        # Add the widgets that will be used for spectral fitting
        # These will later be handed over to the Handler class.
        self.spectral_widgets = {
            'P1': p_spectra_comp1, 'S1': s_spectra_comp1,
            'P2': p_spectra_comp2, 'S2': s_spectra_comp2,
            'P3': p_spectra_comp3, 'S3': s_spectra_comp3,
            'StoP': s_to_p_ratio, 'tstar-fc': tstar_fc}

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0 ,0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(spec_splitter)
        self.setLayout(main_layout)

        self._link_widgets()

        # Add a legend to the main S-wave plotItem
        self.spectral_widgets['S1'].makeLegend()
        
    def registerMediator(self, mediator):
        self.mediator = mediator
        for tag in ['P1', 'S1']:
            self.spectral_widgets[tag].registerSpectralMediator(
                self.mediator)
        self.spectral_widgets['StoP'].registerMediator(
            self.mediator)
    
    def registerFitter(self, fitter):
        self.fitter = fitter

    def _link_widgets(self):
        # Share x and y axis of widgets
        self.spectral_widgets['P2'].plot_widget.setXLink("Pcomp1")
        self.spectral_widgets['P3'].plot_widget.setXLink("Pcomp2")
        self.spectral_widgets['P2'].plot_widget.setYLink("Pcomp1")
        self.spectral_widgets['P3'].plot_widget.setYLink("Pcomp2")

        self.spectral_widgets['S2'].plot_widget.setXLink("Scomp1")
        self.spectral_widgets['S3'].plot_widget.setXLink("Scomp2")
        self.spectral_widgets['S2'].plot_widget.setYLink("Scomp1")
        self.spectral_widgets['S3'].plot_widget.setYLink("Scomp2")

        self.spectral_widgets['S1'].plot_widget.setXLink("Pcomp1")
        self.spectral_widgets['S1'].plot_widget.setYLink("Pcomp1")

        for tag in ['P1', 'S1']:
            self.spectral_widgets[tag].setRegionsMovable(True)

        # Add the plot items and their uncertaintites for 
        # synchronization. When main widget is hidden or
        # shown, the other widgets will be hidden or shown
        # as well in all plot panels.
        master = self.spectral_widgets['S1']
        self.syncronizer = Syncronizer(master=master, parent=self)
        for tag in ['P1', 'P2', 'P3', 'S1', 'S2', 'S3']:
            self.syncronizer.add(
                self.spectral_widgets[tag].handle_legend_clicked)
        self.syncronizer.start()

    def h_over_v(self):
        # P-wave
        z = self.fitter.get_P_spectrum('Z')[1:]
        n = self.fitter.get_P_spectrum('N')[1:]
        e = self.fitter.get_P_spectrum('E')[1:]
        freq = self.fitter.get_P_frequency()[1:]
        hv = np.sqrt((10**(0.1*n) + 10**(0.1*e)) / 10**(0.1*z))
        self.spectral_widgets['StoP'].h_over_v_for_P(
            np.log10(freq), np.log10(hv))

        # S-wave
        z = self.fitter.get_S_spectrum('Z')[1:]
        n = self.fitter.get_S_spectrum('N')[1:]
        e = self.fitter.get_S_spectrum('E')[1:]
        freq = self.fitter.get_S_frequency()[1:]
        hv = np.sqrt((10**(0.1*n) + 10**(0.1*e)) / 10**(0.1*z))
        self.spectral_widgets['StoP'].h_over_v_for_S(
            np.log10(freq), np.log10(hv))

    def update_spectra_downlinked(self, fitting_parameters):
        # Get the current selected component from fitting parameters
        selected_component = fitting_parameters.get_selected_component()

        self.spectral_widgets['P1'].setTitle(
            "P phase [{}]".format(selected_component))
        self.spectral_widgets['S1'].setTitle(
            "S phase [{}]".format(selected_component))

        noise_psd = self.fitter.get_noise_spectrum(selected_component)[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency()[1:])
        self.spectral_widgets['P1'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S1'].update('noise', noise_freq, noise_psd)
        
        P_psd = self.fitter.get_P_spectrum(selected_component)[1:]
        P_freq = np.log10(self.fitter.get_P_frequency()[1:])
        self.spectral_widgets['P1'].update('phase', P_freq, P_psd)

        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(selected_component, 'P')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['P1'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])

        S_psd = self.fitter.get_S_spectrum(selected_component)[1:]
        S_freq = np.log10(self.fitter.get_S_frequency()[1:])
        self.spectral_widgets['S1'].update('phase', S_freq, S_psd)

        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(selected_component, 'S')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['S1'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])
        
        # Remove the current component and plot the other two that are left
        other_components = ['Z', 'N', 'E']
        other_components.remove(selected_component)
        
        self.spectral_widgets['P2'].setTitle(
            "P phase [{}]".format(other_components[0]))
        self.spectral_widgets['S2'].setTitle(
            "S phase [{}]".format(other_components[0]))

        noise_psd = self.fitter.get_noise_spectrum(other_components[0])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency()[1:])
        self.spectral_widgets['P2'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S2'].update('noise', noise_freq, noise_psd)

        P_psd = self.fitter.get_P_spectrum(other_components[0])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency()[1:])
        self.spectral_widgets['P2'].update('phase', P_freq, P_psd)
        S_psd = self.fitter.get_S_spectrum(other_components[0])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency()[1:])
        self.spectral_widgets['S2'].update('phase', S_freq, S_psd)

        # Plot the uncertainties for fitting in the second component
        # panels.
        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(other_components[0], 'P')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['P2'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])
            
        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(other_components[0], 'S')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['S2'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])
            
        self.spectral_widgets['P3'].setTitle(
            "P phase [{}]".format(other_components[1]))
        self.spectral_widgets['S3'].setTitle(
            "S phase [{}]".format(other_components[1]))

        noise_psd = self.fitter.get_noise_spectrum(other_components[1])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency()[1:])
        self.spectral_widgets['P3'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S3'].update('noise', noise_freq, noise_psd)

        P_psd = self.fitter.get_P_spectrum(other_components[1])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency()[1:])
        self.spectral_widgets['P3'].update('phase', P_freq, P_psd)
        S_psd = self.fitter.get_S_spectrum(other_components[1])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency()[1:])
        self.spectral_widgets['S3'].update('phase', S_freq, S_psd)

        # Plot the uncertainties for fitting in the third component
        # panels.
        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(other_components[1], 'P')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['P3'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])
            
        fmin, ymin, fmax, ymax = self.fitter.get_uncertainty(other_components[1], 'S')
        if fmin is not None and fmax is not None:
            self.spectral_widgets['S3'].uncertainty(
                np.log10(fmin[1:]), ymin[1:], np.log10(fmax[1:]), ymax[1:])

    def update_spectra_denoised(self, fitting_parameters):
        # Get the current selected component from fitting parameters
        selected_component = fitting_parameters.get_selected_component()

        self.spectral_widgets['P1'].setTitle(
            "P phase [{}]".format(selected_component))
        self.spectral_widgets['S1'].setTitle(
            "S phase [{}]".format(selected_component))

        # Noise for P and S panel  - main component
        noise_psd = self.fitter.get_noise_spectrum_DL(selected_component)[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DL()[1:])
        self.spectral_widgets['P1'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S1'].update('noise', noise_freq, noise_psd)
        
        # P for main component
        P_psd = self.fitter.get_P_spectrum_DL(selected_component)[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DL()[1:])
        self.spectral_widgets['P1'].update('phase', P_freq, P_psd)

        # S for main component
        S_psd = self.fitter.get_S_spectrum_DL(selected_component)[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DL()[1:])
        self.spectral_widgets['S1'].update('phase', S_freq, S_psd)

        # Remove the current component and plot the other two that are left
        other_components = ['Z', 'N', 'E']
        other_components.remove(selected_component)
        
        self.spectral_widgets['P2'].setTitle(
            "P phase [{}]".format(other_components[0]))
        self.spectral_widgets['S2'].setTitle(
            "S phase [{}]".format(other_components[0]))
        self.spectral_widgets['P3'].setTitle(
            "P phase [{}]".format(other_components[1]))
        self.spectral_widgets['S3'].setTitle(
            "S phase [{}]".format(other_components[1]))

        # Second component
        # Noise for P and S panel  - second component
        noise_psd = self.fitter.get_noise_spectrum_DL(other_components[0])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DL()[1:])
        self.spectral_widgets['P2'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S2'].update('noise', noise_freq, noise_psd)
        
        # P for second component
        P_psd = self.fitter.get_P_spectrum_DL(other_components[0])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DL()[1:])
        self.spectral_widgets['P2'].update('phase', P_freq, P_psd)

        # S for second component
        S_psd = self.fitter.get_S_spectrum_DL(other_components[0])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DL()[1:])
        self.spectral_widgets['S2'].update('phase', S_freq, S_psd)

        # Third component
        # Noise for P and S panel  - third component
        noise_psd = self.fitter.get_noise_spectrum_DL(other_components[1])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DL()[1:])
        self.spectral_widgets['P3'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S3'].update('noise', noise_freq, noise_psd)
        
        # P for third component
        P_psd = self.fitter.get_P_spectrum_DL(other_components[1])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DL()[1:])
        self.spectral_widgets['P3'].update('phase', P_freq, P_psd)

        # S for third component
        S_psd = self.fitter.get_S_spectrum_DL(other_components[1])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DL()[1:])
        self.spectral_widgets['S3'].update('phase', S_freq, S_psd)

    def update_spectra_deglitched(self, fitting_parameters):
        # Get the current selected component from fitting parameters
        selected_component = fitting_parameters.get_selected_component()

        self.spectral_widgets['P1'].setTitle(
            "P phase [{}]".format(selected_component))
        self.spectral_widgets['S1'].setTitle(
            "S phase [{}]".format(selected_component))

        # Noise for P and S panel  - main component
        noise_psd = self.fitter.get_noise_spectrum_DG(selected_component)[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DG()[1:])
        self.spectral_widgets['P1'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S1'].update('noise', noise_freq, noise_psd)
        
        # P for main component
        P_psd = self.fitter.get_P_spectrum_DG(selected_component)[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DG()[1:])
        self.spectral_widgets['P1'].update('phase', P_freq, P_psd)

        # S for main component
        S_psd = self.fitter.get_S_spectrum_DG(selected_component)[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DG()[1:])
        self.spectral_widgets['S1'].update('phase', S_freq, S_psd)

        # Remove the current component and plot the other two that are left
        other_components = ['Z', 'N', 'E']
        other_components.remove(selected_component)
        
        self.spectral_widgets['P2'].setTitle(
            "P phase [{}]".format(other_components[0]))
        self.spectral_widgets['S2'].setTitle(
            "S phase [{}]".format(other_components[0]))
        self.spectral_widgets['P3'].setTitle(
            "P phase [{}]".format(other_components[1]))
        self.spectral_widgets['S3'].setTitle(
            "S phase [{}]".format(other_components[1]))

        # Second component
        # Noise for P and S panel  - second component
        noise_psd = self.fitter.get_noise_spectrum_DG(other_components[0])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DG()[1:])
        self.spectral_widgets['P2'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S2'].update('noise', noise_freq, noise_psd)
        
        # P for second component
        P_psd = self.fitter.get_P_spectrum_DG(other_components[0])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DG()[1:])
        self.spectral_widgets['P2'].update('phase', P_freq, P_psd)

        # S for second component
        S_psd = self.fitter.get_S_spectrum_DG(other_components[0])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DG()[1:])
        self.spectral_widgets['S2'].update('phase', S_freq, S_psd)

        # Third component
        # Noise for P and S panel  - third component
        noise_psd = self.fitter.get_noise_spectrum_DL(other_components[1])[1:]
        noise_freq = np.log10(self.fitter.get_noise_frequency_DL()[1:])
        self.spectral_widgets['P3'].update('noise', noise_freq, noise_psd)
        self.spectral_widgets['S3'].update('noise', noise_freq, noise_psd)
        
        # P for third component
        P_psd = self.fitter.get_P_spectrum_DL(other_components[1])[1:]
        P_freq = np.log10(self.fitter.get_P_frequency_DL()[1:])
        self.spectral_widgets['P3'].update('phase', P_freq, P_psd)

        # S for third component
        S_psd = self.fitter.get_S_spectrum_DL(other_components[1])[1:]
        S_freq = np.log10(self.fitter.get_S_frequency_DL()[1:])
        self.spectral_widgets['S3'].update('phase', S_freq, S_psd)


    def update_spectra(self, fitting_parameters, dataset="Downlinked"):
        logging.getLogger().info(
            "[{}] Updating children".format(self.__class__.__name__))
        
        if dataset == "Denoised":
            self.update_spectra_denoised(fitting_parameters)
        elif dataset == "Deglitched":
            self.update_spectra_deglitched(fitting_parameters)
        else:
            self.update_spectra_downlinked(fitting_parameters)
    
    def update_frequency_ranges(self, fitting_pool):
        # Get the current selected component from the 
        # fitting parameters pool
        selected_component = fitting_pool.get_selected_component()

        # P1 and StoP widgets
        p_fmin = fitting_pool.get_value(selected_component, 'fminP')
        p_fmax = fitting_pool.get_value(selected_component, 'fmaxP')
        self.spectral_widgets['P1'].axvspan(fmin=p_fmin, fmax=p_fmax)
        
        # Main S-component widget
        s_fmin = fitting_pool.get_value(selected_component, 'fminS')
        s_fmax = fitting_pool.get_value(selected_component, 'fmaxS')
        self.spectral_widgets['S1'].axvspan(fmin=s_fmin, fmax=s_fmax)
        
        # Mark the most narrow frequency range using both P and S
        self.spectral_widgets['StoP'].axvspan(
            fmin=max(p_fmin, s_fmin), fmax=min(p_fmax, s_fmax))

    def _update_stop_ratio(self, fitting_parameters, results):
        """ Update the S/P panel after fitting """
        selected_component = fitting_parameters.get_selected_component()
        
        x = np.log10(results[selected_component]['SP_f_noise'][1:])
        y = results[selected_component]['SP_y_ratio'][1:]
        offset = fitting_parameters.get_value(selected_component, 'StoPratio')
        min_offset = fitting_parameters.get_value(selected_component, 'StoP-low')
        max_offset = fitting_parameters.get_value(selected_component, 'StoP-high')
        
        # Update the StoP plot with its uncertainty
        self.spectral_widgets['StoP'].update(
            x, y, offset, uncertainty=(min_offset, max_offset))
        
        # Mark the most narrow frequency range using both P and S
        p_fmin = fitting_parameters.get_value(selected_component, 'fminP')
        p_fmax = fitting_parameters.get_value(selected_component, 'fmaxP')
        s_fmin = fitting_parameters.get_value(selected_component, 'fminS')
        s_fmax = fitting_parameters.get_value(selected_component, 'fmaxS')
        fmin = max(p_fmin, s_fmin)
        fmax = min(p_fmax, s_fmax)
        self.spectral_widgets['StoP'].axvspan(fmin=fmin, fmax=fmax)


    def _update_misfits(self, fitting_parameters, results):
        """ Update the fitting misfit plot item """
        # Get the active component. The meshgrid is created for 
        # each component separately.
        selected_component = fitting_parameters.get_selected_component()
    
        # Axis to create the meshgrid  
        log_ffcs = results[selected_component]['log_ffcs'] 
        log_ttstars = results[selected_component]['log_ttstars'] 
        prob = results[selected_component]['prob']
        
        # Best and manual fitting results
        bestfit = results[selected_component]['bestfit']
        manualfit = results[selected_component]['manualfit']
        
        # Get the ranges. The values in the GUI are in absolute values
        # Ranges are at the event level; component is not needed.
        tstar_low = fitting_parameters.get_value(None, 'tstar-low')
        tstar_high = fitting_parameters.get_value(None, 'tstar-high')
        fc_low = fitting_parameters.get_value(None, 'cornerfreq-low')
        fc_high = fitting_parameters.get_value(None, 'cornerfreq-high')

        # Update the misfit plot
        self.spectral_widgets['tstar-fc'].updateMisfit(
            log_ffcs, log_ttstars, prob, bestfit, manualfit,
            tstar_uncert=[tstar_low, tstar_high], fc_uncert=[fc_low, fc_high])

    def _update_spectral_widget(self, widget_name, component, 
                               fitting_parameters, results, phase):
        """ Helper method to update the spectral widgets with the 
        fitting results"""
        # Update the frequency ranges
        fmin = fitting_parameters.get_value(component, f'fmin{phase}')
        fmax = fitting_parameters.get_value(component, f'fmax{phase}')
        if fmin and fmax:
            self.spectral_widgets[widget_name].axvspan(fmin=fmin, fmax=fmax)

        # Update the best fit curve
        noise_freq = np.log10(results[component][f'f_noise_masked{phase}'])
        fit = results[component][f'y_best_fit_{phase}']
        self.spectral_widgets[widget_name].update("best-fit", noise_freq, fit)

        # Update the manual fit curve
        noise_freq = np.log10(results[component][f'f_phase_{phase}'][1:])
        fit = results[component][f'y_lorentz_new_plot_{phase}'][1:]
        self.spectral_widgets[widget_name].update("manual-fit", noise_freq, fit)


    def update_fitting(self, fitting_parameters, results):
        # Get the current selected component from fitting parameters
        selected_component = fitting_parameters.get_selected_component()
        # Remove the current component and plot the other two that are left
        other_components = ['Z', 'N', 'E']
        other_components.remove(selected_component)

        # Update the misfit plot
        self._update_misfits(fitting_parameters, results)    

        # Update the S/P plot 
        self._update_stop_ratio(fitting_parameters, results)

        # Update the spectral widgets
        self._update_spectral_widget('P1', selected_component, fitting_parameters, results, 'P')
        self._update_spectral_widget('S1', selected_component, fitting_parameters, results, 'S')
        self._update_spectral_widget('P2', other_components[0], fitting_parameters, results, 'P')
        self._update_spectral_widget('S2', other_components[0], fitting_parameters, results, 'S')
        self._update_spectral_widget('P3', other_components[1], fitting_parameters, results, 'P')
        self._update_spectral_widget('S3', other_components[1], fitting_parameters, results, 'S')
        
    def showHighSPSPlotItems(self, fitting_parameters, show):
        if show:
            # Selected main component
            component = fitting_parameters.get_selected_component()
            others = ['Z', 'N', 'E']
            others.remove(component)

            try:
                noise_psd = self.fitter.get_noise_spectrum_SP(component)[1:]
                noise_freq = np.log10(self.fitter.get_noise_frequency_SP()[1:])
                self.spectral_widgets['P1'].update("noise-high", noise_freq, noise_psd)
                self.spectral_widgets['S1'].update("noise-high", noise_freq, noise_psd)
            except KeyError:
                for tag in ['P1', 'S1']:
                    self.spectral_widgets[tag].update("noise-high", [], []) 
                logging.getLogger().critical(
                    "[{}] High-sps noise is not in the data".format(self.__class__.__name__))

            try:
                P_psd = self.fitter.get_P_spectrum_SP(component)[1:]
                P_freq = np.log10(self.fitter.get_P_frequency_SP()[1:])
                self.spectral_widgets['P1'].update("phase-high", P_freq, P_psd)
            except KeyError:
                self.spectral_widgets['P1'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps P is not in the data".format(self.__class__.__name__))

            try:
                S_psd = self.fitter.get_S_spectrum_SP(component)[1:]
                S_freq = np.log10(self.fitter.get_S_frequency_SP()[1:])
                self.spectral_widgets['S1'].update("phase-high", S_freq, S_psd)
            except KeyError:
                self.spectral_widgets['S1'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps S is not in the data".format(self.__class__.__name__))

            try:
                noise_psd = self.fitter.get_noise_spectrum_SP(others[0])[1:]
                noise_freq = np.log10(self.fitter.get_noise_frequency_SP()[1:])
                self.spectral_widgets['P2'].update("noise-high", noise_freq, noise_psd)
                self.spectral_widgets['S2'].update("noise-high", noise_freq, noise_psd)
            except KeyError:
                for tag in ['P2', 'S2']:
                    self.spectral_widgets[tag].update("noise-high", [], []) 
                logging.getLogger().critical(
                    "[{}] High-sps noise is not in the data".format(self.__class__.__name__))
                
            try:
                P_psd = self.fitter.get_P_spectrum_SP(others[0])[1:]
                P_freq = np.log10(self.fitter.get_P_frequency_SP()[1:])
                self.spectral_widgets['P2'].update("phase-high", P_freq, P_psd)
            except KeyError:
                self.spectral_widgets['P2'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps P is not in the data".format(self.__class__.__name__))
                
            try:
                S_psd = self.fitter.get_S_spectrum_SP(others[0])[1:]
                S_freq = np.log10(self.fitter.get_S_frequency_SP()[1:])
                self.spectral_widgets['S2'].update("phase-high", S_freq, S_psd)
            except KeyError:
                self.spectral_widgets['S2'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps S is not in the data".format(self.__class__.__name__))
                
            try:
                noise_psd = self.fitter.get_noise_spectrum_SP(others[1])[1:]
                noise_freq = np.log10(self.fitter.get_noise_frequency_SP()[1:])
                self.spectral_widgets['P3'].update("noise-high", noise_freq, noise_psd)
                self.spectral_widgets['S3'].update("noise-high", noise_freq, noise_psd)
            except KeyError:
                for tag in ['P3', 'S3']:
                    self.spectral_widgets[tag].update("noise-high", [], []) 
                logging.getLogger().critical(
                    "[{}] High-sps noise is not in the data".format(self.__class__.__name__))
                
            try:
                P_psd = self.fitter.get_P_spectrum_SP(others[1])[1:]
                P_freq = np.log10(self.fitter.get_P_frequency_SP()[1:])
                self.spectral_widgets['P3'].update("phase-high", P_freq, P_psd)
            except KeyError:
                self.spectral_widgets['P3'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps P is not in the data".format(self.__class__.__name__))
                
            try:
                S_psd = self.fitter.get_S_spectrum_SP(others[1])[1:]
                S_freq = np.log10(self.fitter.get_S_frequency_SP()[1:])
                self.spectral_widgets['S3'].update("phase-high", S_freq, S_psd)
            except KeyError:
                self.spectral_widgets['S3'].update("phase-high", [], [])
                logging.getLogger().critical(
                    "[{}] High-sps S is not in the data".format(self.__class__.__name__))
                
        for tag in ['P1', 'P2', 'P3', 'S1', 'S2', 'S3']:
            self.spectral_widgets[tag].showHighSPSPlotItems(show)
        
    # def showHighSPSPlotItems(self, show):
    #     widget_tags = ['P1', 'S1', 'P2', 'S2', 'P3', 'S3']

    #     if show:
    #         components = ['Z', 'N', 'E']

    #         for comp, tag in itertools.product(components, widget_tags):
    #             self._show_highsps_spectrum('noise', comp, tag)
    #             self._show_highsps_spectrum('P', comp, tag)
    #             self._show_highsps_spectrum('S', comp, tag)

    #     for tag in widget_tags:
    #         self.spectral_widgets[tag].showHighSPSPlotItems(show)

    # def _show_highsps_spectrum(self, spectrum_type, component, tag):
    #     """ Helper method to show or hide the high-sps spectra """
    #     try:
    #         if spectrum_type == 'noise':
    #             psd = self.fitter.get_noise_spectrum_SP(component)[1:]
    #             freq = np.log10(self.fitter.get_noise_frequency_SP()[1:])

    #         elif spectrum_type == 'P':
    #             psd = self.fitter.get_P_spectrum_SP(component)[1:]
    #             freq = np.log10(self.fitter.get_P_frequency_SP()[1:])

    #         elif spectrum_type == 'S':
    #             psd = self.fitter.get_S_spectrum_SP(component)[1:]
    #             freq = np.log10(self.fitter.get_S_frequency_SP()[1:])
            
    #         self.spectral_widgets[tag].update(f"{spectrum_type}-high", freq, psd)
    #     except KeyError:
    #         self.spectral_widgets[tag].update(f"{spectrum_type}-high", [], [])
    #         logging.getLogger().critical(
    #             "[{}] High-sps {} is not in the data".format(self.__class__.__name__, spectrum_type))
    