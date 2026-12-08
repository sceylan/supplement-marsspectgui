# -*- coding: utf-8 -*-
"""
This module holds the manager class for the waveform view
and time windows used for spectral calculations and fitting.

Authors: Savas Ceylan, ETH Zurich
"""
import logging
from PyQt5 import QtCore
from PyQt5.QtWidgets import QVBoxLayout, QWidget, QGroupBox
import pyqtgraph as pg
import numpy as np
import copy

from pyqtgraph.Point import Point
from ..datapool import FittingParameterPool, WaveformParameterPool
from .filtercontrolpanel import FilterControlPanel
from obspy import UTCDateTime

class TimeROI(pg.ROI):
    def __init__(self, pos, size=..., angle=0, invertible=False, 
                 maxBounds=None, snapSize=1, scaleSnap=False, 
                 translateSnap=False, rotateSnap=False, parent=None, 
                 pen=None, hoverPen=None, handlePen=None, handleHoverPen=None, 
                 movable=True, rotatable=True, resizable=True, removable=False, 
                 aspectLocked=False):
        super().__init__(pos, size, angle, invertible, maxBounds, snapSize, 
                         scaleSnap, translateSnap, rotateSnap, parent, pen, 
                         hoverPen, handlePen, handleHoverPen, movable, rotatable, 
                         resizable, removable, aspectLocked)

    def addScaleHandle(self, pos, center, axes=None, item=None, 
                       name=None, lockAspect=False, index=None):
        self.handleSize = 8
        self.handleWidth = 10
        return super().addScaleHandle(pos, center, axes, item, name, lockAspect, index)

class WaveformWidget(QWidget):
    """
    The main role of this class to manage the three-component waveforms
    depending on the filtering parameters that are passed on. It also
    controls the time windows for noise, P- and S-wave windows for 
    spectral calculations via region-of-interest widgets.
    """
    def __init__(self):
        super().__init__()

        # Local copies of GUI control and fitting parameters
        self.parameters = None
        self.fitting_parameters = None
        self.event = None

        # Mediator between this widget and the filter control panel
        self.mediator = None
        self.spectra_mediator = None
        self.event_mediator = None

        # Start times of all three components
        self.starttimes = {'Z': None, 'N': None, 'E': None}

        # Local copies of spectral time windows for updating
        # ROI widgets depending on the options
        self.spectral_windows = {'self': {}, 'catalog': {}, 'default': {}}

        # The fitter class for all data related issues
        self.fitter = None

        # Widgets that need to be updated when data has changed
        self.observers = []

        # Create a PlotWidgets for a three-component seismogram
        self.plot_widgets = [pg.PlotWidget(name=str(idx)) for idx in range(3)]
        self.plot_widgets[0].addLegend(offset=-1, labelTextSize='10')
        self.plot_widgets[1].addLegend(offset=-1, labelTextSize='10')
        self.plot_widgets[2].addLegend(offset=-1, labelTextSize='10')

        # Create ROI instances for the noise and signal windows
        self.noise_rois =[self._createROI(color='gray') for _ in range(3)]
        self.pwindow_rois =[self._createROI(color='red') for _ in range(3)]
        self.swindow_rois =[self._createROI(color='blue') for _ in range(3)]
        
        # The plot data items for waveforms
        self.plot_data_items = self._createPlotDataItems()

        # Seismic phase picks
        self.P_plot_items, self.S_plot_items = self._createPhaseDataItems()

        # Set up layout
        layout = QVBoxLayout()
        layout.setContentsMargins(0 ,0, 0, 0)
        layout.setSpacing(0)
        for widget in self.getPlotWidgets():
            layout.addWidget(widget, 0)
            widget.setBackground('w')
            
        self.setLayout(layout)
        
        # Final widget adjustments for linking signals/slots, axis etc.
        self._link_widgets()

    def registerMediator(self, mediator):
        self.mediator = mediator

    def registerSpectraMediator(self, mediator):
        self.spectra_mediator = mediator

    def registerEventMediator(self, mediator):
        self.event_mediator = mediator

    def registerFitter(self, fitter):
        self.fitter = fitter

    def notifyObservers(self):
        for observer in self.observers:
            observer.update()

    def registerObserver(self, observer):
        self.observers.append(observer)

    @staticmethod
    def component_labels():
        return [FittingParameterPool.COMPONENT_Z, 
                FittingParameterPool.COMPONENT_N, 
                FittingParameterPool.COMPONENT_E]


    def rescalePlotWidgets(self, limit):
        """ 
        Rescales the plotwidgets after each update trigger. 
        Setting only one widget is enough since all three components
        axes are linked to each other. 
        """
        widget = self.getPlotWidgets()[0]
        widget.setYRange(-limit, limit)
                
    def getPlotWidgets(self):
        return self.plot_widgets

    def getComponentWidget(self, component):
        if component == FittingParameterPool.COMPONENT_Z:
            return self.plot_widgets[0]
        elif component == FittingParameterPool.COMPONENT_N:
            return self.plot_widgets[1]
        else:
            return self.plot_widgets[2]

    def getPlotDataItem(self, component):
        if component == FittingParameterPool.COMPONENT_Z:
            return self.plot_data_items[0]
        elif component == FittingParameterPool.COMPONENT_N:
            return self.plot_data_items[1]
        else:
            return self.plot_data_items[2]
        
    def getPhaseDataItem(self, component):
        if component == FittingParameterPool.COMPONENT_Z:
            return self.P_plot_items[0], self.S_plot_items[0]
        elif component == FittingParameterPool.COMPONENT_N:
            return self.P_plot_items[1], self.S_plot_items[1]
        else:
            return self.P_plot_items[2], self.S_plot_items[2]

    def getROI(self, component, phase):
        if component == FittingParameterPool.COMPONENT_Z:
            if phase in ["noise", "Noise", "NOISE"]:
                return self.noise_rois[0]
            elif phase in ['P', 'p']:
                return self.pwindow_rois[0]
            else:
                return self.swindow_rois[0]
            
        elif component == FittingParameterPool.COMPONENT_N:
            if phase in ["noise", "Noise", "NOISE"]:
                return self.noise_rois[1]
            elif phase in ['P', 'p']:
                return self.pwindow_rois[1]
            else:
                return self.swindow_rois[1]

        else:
            if phase in ["noise", "Noise", "NOISE"]:
                return self.noise_rois[2]
            elif phase in ['P', 'p']:
                return self.pwindow_rois[2]
            else:
                return self.swindow_rois[2]
            
    def connectAllSignals(self):
        for idx in range(3):
            # Connect only the region change started signal. This way, we will know
            # which roi is being dragged. Then we will disconnect this signal and
            # connect the dragFinished signal to detect the action end. Since same 
            # group ROIs move together, only the clicked one should be handling
            # the drag action.   
            self.noise_rois[idx].sigRegionChangeStarted.connect(
                self.handle_roi_dragged_started)
            self.pwindow_rois[idx].sigRegionChangeStarted.connect(
                self.handle_roi_dragged_started)
            self.swindow_rois[idx].sigRegionChangeStarted.connect(
                self.handle_roi_dragged_started)

    def disconnectAllSignals(self):
        # Nothing to disconnect for this class. It is performed
        # dynamically in the ROI region change signals.
        pass
        

    def _link_widgets(self):
        """ 
        Method to handle widget signal connections with slots and 
        shared axis for seismic waveform widgets 
        """
        # Share x and y axis of the seismogram widgets
        self.plot_widgets[1].setXLink("0")
        self.plot_widgets[2].setXLink("1")
        self.plot_widgets[1].setYLink("0")
        self.plot_widgets[2].setYLink("1")

        # Now add the objects into the seismogram widgets
        for idx, plot_widget in enumerate(self.getPlotWidgets()):
            plot_widget.addItem(self.noise_rois[idx])
            plot_widget.addItem(self.pwindow_rois[idx])
            plot_widget.addItem(self.swindow_rois[idx])

        # Connect the mouse click event to the phase picking 
        # function for each plot
        for plot_widget in self.getPlotWidgets():
            plot_widget.scene().sigMouseClicked.connect(
                self.create_mouse_click_handler(plot_widget))
            
        # Connect the dragged (sigRegionChanged) and cliked signals 
        # of all ROI objects to the internal handlers
        for roi in self.noise_rois:
            roi.sigRegionChanged.connect(self.handle_roi_dragged)
            roi.sigClicked.connect(self.handle_roi_clicked)
        for roi in self.pwindow_rois:
            roi.sigRegionChanged.connect(self.handle_roi_dragged)
            roi.sigClicked.connect(self.handle_roi_clicked)
        for roi in self.swindow_rois:
            roi.sigRegionChanged.connect(self.handle_roi_dragged)
            roi.sigClicked.connect(self.handle_roi_clicked)
        
        # Connect the drag finished signals. These will need to be
        # disconnected/reconnected from time to time.
        self.disconnectAllSignals()
        self.connectAllSignals()
        
    def handle_roi_clicked(self):
        # Ask the mediator to update back the radio buttons.
        # Region change requires window mode to be set to "manual",
        # which will in turn trigger update in this widget 
        print("Handling ROI clicked")
        self.mediator.handle_window_mode_to_manual()

    def _createPhaseDataItems(self):
        P_items = []
        S_items = []
        for comp in self.component_labels():
            item = pg.PlotDataItem()
            item.setVisible(True)
            item.setPen(pg.mkPen(150, 0, 0, 150, width=3))
            plot_widget = self.getComponentWidget(comp)
            plot_widget.addItem(item)
            P_items.append(item)

            item = pg.PlotDataItem()
            item.setVisible(True)
            item.setPen(pg.mkPen(0, 0, 100, 200, width=3))
            plot_widget = self.getComponentWidget(comp)
            plot_widget.addItem(item)
            S_items.append(item)

        return P_items, S_items

    def _createPlotDataItems(self):
        plot_items = []
        names = {'Z': 'Vertical', 'N': 'North-South', 'E': 'East-West'}
        for comp in self.component_labels():
            item = pg.PlotDataItem(name=names[comp])
            item.setVisible(True)
            item.setPen(pg.mkPen(0, 0, 0, 100))

            plot_widget = self.getComponentWidget(comp)
            plot_widget.addItem(item)

            plot_items.append(item)

        return plot_items

    def _createROI(self, color='gray'):
        if color == 'red':
            pen = pg.mkPen(color=(120, 0, 0, 200), width=3)
        elif color == 'blue':
            pen = pg.mkPen(color=(0, 0, 100, 200), width=3)
        else:
            pen = pg.mkPen(color=(100, 100, 100, 100), width=3)

        handle_pen = pg.mkPen(color=(200, 0, 139, 200), width=5)
        hover_pen = pg.mkPen(color=(139, 200, 139, 200), width=5)

        roi= pg.ROI([0, 0], [10, 10], pen=pen, handlePen=handle_pen, 
                    hoverPen=hover_pen)
                
        roi.addScaleHandle([1, 0.5], [0.5, 0.5], axes='x')
        roi.addScaleHandle([0, 0.5], [0.5, 0.5], axes='x')

        for handle in roi.getHandles():
            handle.radius = 6
            handle.pen.setWidth(2)
            handle.buildPath()
            handle.update()

        return roi


    def handle_roi_dragged_started(self, roi):
        # First connect the drag finished signal to complete the 
        # following up on this action chain 
        roi.sigRegionChangeFinished.connect(
            self.handle_roi_dragged_finished)

        # Now that we know which roi is being dragged, we can
        # stop following it. Disconnect the changeStarted signal.
        roi.sigRegionChangeStarted.disconnect(
            self.handle_roi_dragged_started)

    def handle_roi_dragged_finished(self, roi):
        # Now swap back the signals. Disconnect the dragFinished
        # then below connect dragStarted
        roi.sigRegionChangeFinished.disconnect(
            self.handle_roi_dragged_finished)

        # Store the new position internally
        self.spectral_windows['self'] = copy.copy(self.get_roi_windows())
        logging.getLogger().info(
            "[{}] Copied ROI windows ".format(self.__class__.__name__))

        # Let the mediator know that user changed the time windows. 
        # This class no longer uses notifiers for but handles everything 
        # via the mediator.
        # self.notifyObservers()
        logging.getLogger().debug(
            "[{}] A time window has changed. " 
            "Notifying spectral widgets".format(self.__class__.__name__))
        self.spectra_mediator.handle_time_windows_changed(update_all_components=True)

        # This is important: Connect the dragStarted back so that we
        # can continue tracking the ROI objects. 
        roi.sigRegionChangeStarted.connect(
            self.handle_roi_dragged_started)
        
    def handle_roi_dragged(self, roi):
        """ Slot function to handle the sigDragged signal of the ROI widgets """ 
        def _handle_move(_moved_roi):
            # Disconnect the sigRegionChanged signal temporarily to avoid 
            # feedback loop in between ROIs. 
            _moved_roi.sigRegionChanged.disconnect(self.handle_roi_dragged)
            
            # Move the ROI 
            _moved_roi.setSize(roi.size())
            _moved_roi.setPos(roi.pos())

            # Reconnect the signal
            _moved_roi.sigRegionChanged.connect(self.handle_roi_dragged)
            
        if roi in self.noise_rois:
            for _move in self.noise_rois:
                if _move is not roi:
                    _handle_move(_move)

        elif roi in self.pwindow_rois:
            for _move in self.pwindow_rois:
                if _move is not roi:
                   _handle_move(_move)

        elif roi in self.swindow_rois:
            for _move in self.swindow_rois:
                if _move is not roi:
                    _handle_move(_move)

    def get_time_windows_utc(self):
        """ Return ROI windows in UTC """
        windows = copy.deepcopy(self.get_roi_windows())

        for key, _ in windows.items():
            windows[key] = self.starttimes['Z'] + windows[key]
        
        return windows
    
    def get_roi_windows(self):
        noise_start = self.noise_rois[0].pos()[0]
        noise_end = self.noise_rois[0].pos()[0] + self.noise_rois[0].size()[0]
        p_start = self.pwindow_rois[0].pos()[0]
        p_end = self.pwindow_rois[0].pos()[0] + self.pwindow_rois[0].size()[0]
        s_start = self.swindow_rois[0].pos()[0]
        s_end = self.swindow_rois[0].pos()[0] + self.swindow_rois[0].size()[0]

        return {'noise_start': noise_start, 'noise_end': noise_end,
                'P_spectral_start': p_start, 'P_spectral_end': p_end,
                'S_spectral_start': s_start, 'S_spectral_end': s_end}
    
    def get_spectral_windows_selection(self, parameters):
        # User wants to see spectral windows as in the catalog
        if parameters.use_catalog_windows:
            windows = self.spectral_windows['catalog'] 
            logging.getLogger().info("[{}] Loading windows from catalog".format(
                self.__class__.__name__))
                    
        # User wants to see the windows he/she adjusted with the ROIs
        elif parameters.use_manual_windows:
            windows = self.spectral_windows['self'] 
            logging.getLogger().info("[{}] Loading manually adjusted windows".format(
                self.__class__.__name__))
                    
        # Default standard windows with respect to phase picks
        elif parameters.use_default_windows:
            windows = self.spectral_windows['default'] 
            logging.getLogger().info("[{}] Loading default windows".format(
                self.__class__.__name__))
            
        else:
            logging.getLogger().error("[{}] No time windows for spectra".format(
                self.__class__.__name__))
            windows = self.spectral_windows['default']

        return {'noise_start': windows['noise_start'], 
                'noise_end': windows['noise_end'],
                'P_spectral_start': windows['P_spectral_start'], 
                'P_spectral_end': windows['P_spectral_end'],
                'S_spectral_start': windows['S_spectral_start'], 
                'S_spectral_end': windows['S_spectral_end']}

        
    def update(self, parameters, fitting_parameters, fitter):
        """ 
        Main method triggered by other classes when a parameter is changed. 
        Then this method checks if an update is needed internally, and 
        performs the waveform visualization as required.
        """
        if self.parameters is None or self.parameters != parameters:
            # Store the new parameters for future actions to check
            # whether an update is needed or not.
            self.parameters = copy.deepcopy(parameters)

            logging.getLogger().info("[WaveformWidget] Notification received."
                                     " Waveforms will be updated")
            
            # The dataset type user selected: Downlinked, Deglitched, or Denoised
            dataset = self.parameters.dataset
            if dataset == WaveformParameterPool.DATASET_NATIVE:
                stream = fitter.event.waveforms_VBB
            elif dataset == WaveformParameterPool.DATASET_DEGLITCHED:
                stream = fitter.event.waveforms_DG
            elif dataset == WaveformParameterPool.DATASET_DENOISED:
                stream = fitter.event.waveforms_DL

            # Clean manual time windows if this is a new event
            if fitter.event != self.event:
                self.spectral_windows['self'] = {}
                self.event = fitter.event

            if stream is None:
                logging.getLogger().error(
                    "[WaveformWidget] {} data does not exist."
                    " Using downlinked VBB instead".format(dataset))
                stream = fitter.event.waveforms_VBB
                self.parameters.dataset = WaveformParameterPool.DATASET_NATIVE
                self.event_mediator.handle_reset_dataset()

            # Time windows used in the spectra, usually from the database
            # unless we override from the values we saved in our output json. 
            if 'noise_start' in fitter.event.picks and \
                len(fitter.event.picks['noise_start']) > 0:
                noise_start = UTCDateTime(fitter.event.picks['noise_start'])
            else:
                noise_start = UTCDateTime(fitter.event.picks['start'])

            if 'noise_end' in fitter.event.picks and \
                len(fitter.event.picks['noise_end']) > 0:
                noise_end = UTCDateTime(fitter.event.picks['noise_end'])
            else:
                noise_end = UTCDateTime(fitter.event.picks['start']) + 30

            if 'P_spectral_start' in fitter.event.picks and \
                len(fitter.event.picks['P_spectral_start']) > 0:
                p_start = UTCDateTime(fitter.event.picks['P_spectral_start'])
            else:
                p_start = UTCDateTime(fitter.event.picks['start']) + 30

            if 'P_spectral_end' in fitter.event.picks and \
                len(fitter.event.picks['P_spectral_end']) > 0:
                p_end = UTCDateTime(fitter.event.picks['P_spectral_end'])
            else:
                p_end = UTCDateTime(fitter.event.picks['start']) + 60

            if 'S_spectral_start' in fitter.event.picks and \
                len(fitter.event.picks['S_spectral_start']) > 0:
                s_start = UTCDateTime(fitter.event.picks['S_spectral_start'])
            else:
                s_start = UTCDateTime(fitter.event.picks['start']) + 90

            if 'S_spectral_end' in fitter.event.picks and \
                len(fitter.event.picks['S_spectral_end']) > 0:
                s_end = UTCDateTime(fitter.event.picks['S_spectral_end'])
            else:
                s_end = UTCDateTime(fitter.event.picks['start']) + 120
                
            # Store the spectral windows as in the catalog
            self.spectral_windows['catalog'] = {
                'noise_start': noise_start, 'noise_end': noise_end,
                'P_spectral_start': p_start, 'P_spectral_end': p_end,
                'S_spectral_start': s_start, 'S_spectral_end': s_end}
            
            # Seismic phases
            try:
                if self.fitter.get_event_type() in ['LF', 'WB', 'BB']:
                    p_phase = fitter.get_pick('P') or fitter.get_pick('PP') or \
                        fitter.get_pick('P1') or fitter.get_pick('x1') or \
                            fitter.get_pick('Pg') or fitter.get_pick('y1') or \
                                fitter.get_pick('start')
                    
                    s_phase = fitter.get_pick('S') or fitter.get_pick('SS') or \
                        fitter.get_pick('S1') or fitter.get_pick('x2') or \
                            fitter.get_pick('Sg') or fitter.get_pick('y2') or \
                                fitter.get_pick('start')
                else:
                    p_phase = fitter.get_pick('P') or fitter.get_pick('PP') or \
                        fitter.get_pick('P1') or fitter.get_pick('Pg') or \
                            fitter.get_pick('y1') or fitter.get_pick('x1') or \
                                fitter.get_pick('start')
                    
                    s_phase = fitter.get_pick('S') or fitter.get_pick('SS') or \
                        fitter.get_pick('S1') or fitter.get_pick('Sg') or \
                            fitter.get_pick('y2') or fitter.get_pick('x2') or \
                                fitter.get_pick('start')
            except:
                p_phase = fitter.get_pick('P') or fitter.get_pick('P1') or \
                    fitter.get_pick('Pg') or fitter.get_pick('x1') or \
                        fitter.get_pick('y1') or fitter.get_pick('start')
                    
                s_phase = fitter.get_pick('S') or fitter.get_pick('S1') or \
                    fitter.get_pick('x2') or fitter.get_pick('Sg') or \
                        fitter.get_pick('y2') or fitter.get_pick('start')
            
            P = UTCDateTime(p_phase)
            S = UTCDateTime(s_phase)
            
            # Set the default values for P and noise spectral windows
            self.spectral_windows['default'] = {
                'P_spectral_start': P - 5, 'P_spectral_end': P + 25,
                'S_spectral_start': S - 5, 'S_spectral_end': S + 25,
                'noise_start': P - 60, 'noise_end': P - 30}
            
            for comp in self.component_labels():
                # Make a copy the data.
                tr = stream.select(channel='*'+comp)[0].copy()

                # Store the trace's start time
                self.starttimes[comp] = tr.stats.starttime

                # The plotDataItem for waveforms, i.e. polyline 
                plot_item = self.getPlotDataItem(component=comp)

                # If user wants to apply a bandpass filter...
                if parameters.filter_apply:
                    tr.filter('bandpass', freqmin=parameters.filter_min_freq, 
                              freqmax=parameters.filter_max_freq, 
                              zerophase=parameters.filter_zero_phase,
                              corners=parameters.filter_order)
                    tr.taper(max_length=60, max_percentage=0.3)
                else:
                    logging.getLogger().warning(
                        "[{}] Filter is turned off. Skipping ".format(
                            self.__class__.__name__))
            
                plot_item.setData(x=tr.times(), y=tr.data)
                
                # 90th percetile of the data just for scaling the y-axes and ROIs
                percentile = np.percentile(tr.data, q=90)
                
                # Mark the seismic phases
                P_item, S_item = self.getPhaseDataItem(component=comp)
                P_item.setToolTip(str(P))
                S_item.setToolTip(str(S))
                if P:
                    P_item.setData([P - tr.stats.starttime, P - tr.stats.starttime], 
                                [-5*percentile, 5*percentile])
                    P_item.setVisible(True)

                    logging.getLogger().info(
                        "[{}] P phase found: {} component".format(
                            self.__class__.__name__, comp))
                else:
                    P_item.setVisible(False)
                    logging.getLogger().warning(
                        "[{}] No P phase found: {} component".format(
                            self.__class__.__name__, comp))
                        
                    
                if S:
                    S_item.setData([S - tr.stats.starttime, S - tr.stats.starttime], 
                                [-5*percentile, 5*percentile])
                    S_item.setVisible(True)

                    logging.getLogger().info(
                        "[{}] S phase found: {} component".format(
                            self.__class__.__name__, comp))
                else:
                    S_item.setVisible(False)
                    logging.getLogger().warning(
                        "[{}] No S phase found: {} component".format(
                            self.__class__.__name__, comp))
                    
                # Add the starttime of the trace to the absolute values from ROIs.
                # The ROI adjustment works on UTCDateTime
                self.correct_for_reference_time(ref_time=tr.stats.starttime, 
                                                windows=self.spectral_windows['self'])
                
                # Noise, P and S windows according to users desire from
                # the catalog, manually assigned or the default values
                try:
                    windows = self.get_spectral_windows_selection(
                        parameters=parameters)
                    
                    # Adjust ROI positions
                    self.set_roi_positions(component=comp, windows=windows, 
                                           roi_height=10*percentile,
                                           ref_time=tr.stats.starttime)
                except KeyError:
                    logging.getLogger().warning(
                        "[{}] The spectral windows are not set yet".format(
                            self.__class__.__name__))

            # Tell the mediator to update the spectral widgets
            self.spectra_mediator.handle_time_windows_changed(
                update_all_components=True)
            
            # Rescale the plot widgets with the last percentile value
            self.rescalePlotWidgets(6*percentile)


    def correct_for_reference_time(self, ref_time, windows):
        """ Add the reference time to the absolute values from ROIs."""
        for key in windows:
            if not isinstance(windows[key], UTCDateTime):
                windows[key] = ref_time + windows[key]


    def set_roi_positions(self, component, ref_time, windows, roi_height):
        """ 
        Helper method to adjust ROI position and size for spectral windows.
        """
        noise_start = windows['noise_start']
        noise_end = windows['noise_end']
        p_start = windows['P_spectral_start']
        p_end = windows['P_spectral_end']
        s_start = windows['S_spectral_start']
        s_end = windows['S_spectral_end']

        # Adjust ROI sizes and positions
        noise_roi = self.getROI(component=component, phase="noise")
        p_roi = self.getROI(component=component, phase="P")
        s_roi = self.getROI(component=component, phase="S")

        # Noise window
        if noise_start and noise_end:
            noise_roi.setSize((noise_end - noise_start, roi_height))
            pos = noise_start - ref_time
            noise_roi.setPos(pos=pos, y=-roi_height/2)

            # Show the ROI if noise window exists
            noise_roi.setVisible(True)

            # Add some tooltips with time stamps etc. for information
            noise_roi.setToolTip(
                "Noise: \nStart: {}\nEnd: {}\nDuration: {:.1f}".format(
                str(noise_start), str(noise_end), noise_end - noise_start))
        else:
            # Don't show the ROI if noise windows are not picked
            noise_roi.setVisible(False)

        # P window
        if p_start and p_end:
            p_roi.setSize((p_end - p_start, roi_height))
            pos = p_start - ref_time 
            p_roi.setPos(pos=pos, y=-roi_height/2)
            p_roi.setVisible(True)

            p_roi.setToolTip(
                "P-spectral: \nStart: {}\nEnd: {}\nDuration: {:.1f}".format(
                str(p_start), str(p_end), p_end - p_start))
        else:
            p_roi.setVisible(False)

        # S window
        if s_start and s_end:
            s_roi.setSize((s_end - s_start, roi_height))
            pos = s_start - ref_time 
            s_roi.setPos(pos=pos, y=-roi_height/2)
            s_roi.setVisible(True)

            s_roi.setToolTip(
                "S-spectral: \nStart: {}\nEnd: {}\nDuration: {:.1f}".format(
                str(s_start), str(s_end), s_end - s_start))
        else:
            s_roi.setVisible(False)

    def create_mouse_click_handler(self, plot_widget):
        def on_mouse_click(event):
            # Get mouse click position
            pos = event.scenePos()

            # Map mouse click position to data coordinates
            x = plot_widget.plotItem.vb.mapSceneToView(pos).x()

            # clicked_on = self.fitter.event.waveforms_VBB[0].stats.starttime + x
            # print(clicked_on)
        
        return on_mouse_click
