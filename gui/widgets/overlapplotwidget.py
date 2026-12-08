# -*- coding: utf-8 -*-
"""
Module for managing the widgets for spectral fitting parameters. 

Authors: Savas Ceylan, ETH Zurich
"""
import logging
import numpy as np
import pyqtgraph as pg
from PyQt5 import QtCore
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import (QSpacerItem, QWidget, QGridLayout, 
                             QFrame, QGroupBox, QLabel, QHBoxLayout,
                             QTabWidget)
from .widgetcore.overlapplotcollection import OverlapPlotCollection
from .widgetcore.scatterplotcollection import ScatterPlotCollection
from .widgetcore.overlaphovervcollection import OverlapHoverVCollection

KNOWN_IMPACTS = ['S1000a', 'S1094b', 'S0986c', 'S0793a',
                 'S0981c', 'S0533a', 'S1034a', 'S1160a']

class OverlapPlotWidget(QWidget):
    """ Container widget for plotting the spectral curves for all events
    using three components and both P- and S-waves."""
    def __init__(self, config=None):
        super().__init__()

        # General config for the application
        self.config = config

        # Store individual widgets in a dict for plot items. Plot items 
        # are StackPlotItemWidget objects which are containers for 
        # pg.PlotWidget with many PlotCurveItems and ScatterItems for spectra
        # and scatter plots.
        _labels = {"xlabel": "Frequency (Hz)", "ylabel": "Displacement (dB)"}
        _fc_A0_labels = {"xlabel": "Corner frequency (Hz)", "ylabel": "A0 (dB)"}
        _fc_dist_labels = {"xlabel": "Corner frequency (Hz)", "ylabel": "Distance (deg)"}
        _h_ver_v_labels = {"xlabel": "Frequency (Hz)", "ylabel": "H/V"}

        self.plot_collections = {
            'Z': {'P': OverlapPlotCollection(**_labels, title="Vertical P", name="ZcompP"),
                  'S': OverlapPlotCollection(**_labels, title="Vertical S", name="ZcompS")},
            'N': {'P': OverlapPlotCollection(**_labels, title="North P", name="NcompP"),
                  'S': OverlapPlotCollection(**_labels, title="North S", name="NcompS")},
            'E': {'P': OverlapPlotCollection(**_labels, title="East P", name="EcompP"),
                  'S': OverlapPlotCollection(**_labels, title="East S", name="EcompS")},
            'fc': ScatterPlotCollection(**_fc_A0_labels, title="fc vs A0", name="fc"),
            'distance': ScatterPlotCollection(**_fc_dist_labels, title="fc vs Distance", name="distance"),
            'h/v-P': OverlapHoverVCollection(**_h_ver_v_labels, title="H/V, P phase", name="h/v-P"),
            'h/v-S': OverlapHoverVCollection(**_h_ver_v_labels, title="H/V, S-phase", name="h/v-S")}

        # Fc vs A0 panel will need a legend
        self.plot_collections['fc'].makeLegend()

        # Pens for coloring the plot items with user's choice
        self.noise_pen = pg.mkPen(color=(20, 20, 20, 200), 
                                  width=0.5, style=QtCore.Qt.DotLine)
        self.marker_edge_pen = pg.mkPen(color=(20, 20, 20, 200), width=0.5)
        self.marker_edge_hover_pen = pg.mkPen(color=(20, 20, 20, 200), width=3)

        self.pens = {
            "uniform": {
                'noise': self.noise_pen,
                'phase': pg.mkPen(color=(39, 146, 245, 150), width=0.6)},
                # 'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3)},
            "phase": {
                'noise': self.noise_pen,
                'P': pg.mkPen(color=(200, 39, 0, 150), width=0.6),
                'S': pg.mkPen(color=(39, 146, 245, 150), width=0.6)},
                # 'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3)},
            "quality": {
                'QA': pg.mkPen(color=(191, 69, 84, 220), width=0.6),
                'QB': pg.mkPen(color=(39, 146, 245, 150), width=0.6),
                'QC': pg.mkPen(color=(122, 164, 90, 150), width=0.6),
                'QD': pg.mkPen(color=(244, 193, 10, 150), width=0.6)},
            "type": {
                'WB': pg.mkPen(color=(126, 41, 84, 220), width=0.6),
                'BB': pg.mkPen(color=(230, 159, 0, 200), width=0.6),
                'LF': pg.mkPen(color=(0, 114, 178, 200), width=0.6),
                'VF': pg.mkPen(color=(86, 180, 233, 250), width=0.6),
                'HF': pg.mkPen(color=(0, 158, 115, 200), width=0.6),
                '24': pg.mkPen(color=(80, 80, 80, 200), width=0.6)},
            "distance": {
                '< 20': pg.mkPen(color=(126, 41, 84, 220), width=0.6),
                '20-35': pg.mkPen(color=(230, 159, 0, 200), width=0.6),
                '35-50': pg.mkPen(color=(0, 114, 178, 200), width=0.6),
                '50-80': pg.mkPen(color=(86, 180, 233, 250), width=0.6),
                '> 80': pg.mkPen(color=(0, 158, 115, 200), width=0.6)}
            }
        
        self.hover_pens = {
            "uniform": {
                'noise': self.noise_pen,
                'phase': pg.mkPen(color=(0, 0, 0, 150), width=2)},
                # 'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3)},
            "phase": {
                'noise': pg.mkPen(self.noise_pen.color(), width=2, style=QtCore.Qt.DotLine),
                'P': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'S': pg.mkPen(color=(0, 0, 0, 150), width=2)},
                # 'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3)},
            "quality": {
                'QA': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'QB': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'QC': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'QD': pg.mkPen(color=(0, 0, 0, 150), width=2)},
            "type": {
                'WB': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'LF': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'BB': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'VF': pg.mkPen(color=(0, 0, 0, 150), width=2),
                'HF': pg.mkPen(color=(0, 0, 0, 150), width=2),
                '24': pg.mkPen(color=(0, 0, 0, 150), width=2)},
            "distance": {
                '< 20': pg.mkPen(color=(0, 0, 0, 150), width=2),
                '20-35': pg.mkPen(color=(0, 0, 0, 150), width=2),
                '35-50': pg.mkPen(color=(0, 0, 0, 150), width=2),
                '50-80': pg.mkPen(color=(0, 0, 0, 150), width=2),
                '> 80': pg.mkPen(color=(0, 0, 0, 150), width=2)}
            }
        
        # Marker symbols and sizes for scatter plot
        self.symbols = {'WB': ('d', 13), 
                        'LF': ('+', 13), 
                        'BB': ('s', 12), 
                        'VF': ('t1', 11), 
                        'HF': ('o', 10), 
                        '24': ('x', 10),
                        'impact': ('star', 14)}
        
        # Brushes for scatter plot
        self.brushes = {
            "type": {
                'WB': pg.mkBrush(color=(126, 41, 84, 220)),
                'BB': pg.mkBrush(color=(230, 159, 0, 200)),
                'LF': pg.mkBrush(color=(0, 114, 178, 200)),
                'VF': pg.mkBrush(color=(85, 110, 174, 200)),
                'HF': pg.mkBrush(color=(0, 158, 115, 200)),
                '24': pg.mkBrush(color=(80, 80, 80, 200))},
            'quality': {
                'QA': pg.mkBrush(color=(191, 69, 84, 180)),
                'QB': pg.mkBrush(color=(39, 146, 245, 180)),
                'QC': pg.mkBrush(color=(122, 164, 90, 180)),
                'QD': pg.mkBrush(color=(244, 193, 10, 180))}
        }

        # OverlapMediator object to handle communication between this
        # widget and the overlap control panel 
        self.mediator = None

        # The control panel
        self.overlap_control_panel = None
        
        # The plot items and event name that are currently highlighted
        self.highlighted_plot_items = None
        self.highlighted_event_name = None
        self.is_highlighted = False

        # Main layout for this widget
        grid_layout = QGridLayout()
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.rowStretch(1)

        # Group the plot items for each component together
        # and add them to the layout
        grid_layout.addWidget(
            self.groupPlotItems(self.plot_collections['Z']['P'], 
                                self.plot_collections['Z']['S']), 0, 0, 2, 1)
        grid_layout.addWidget(
            self.groupPlotItems(self.plot_collections['N']['P'], 
                                self.plot_collections['N']['S']), 0, 1, 2, 1)
        grid_layout.addWidget(
            self.groupPlotItems(self.plot_collections['E']['P'], 
                                self.plot_collections['E']['S']), 0, 2, 2, 1)
        
        # Add the scatter plot items and H/V curves to the layout 
        # using a tab widget
        fc_group = self.groupPlotItems(self.plot_collections['fc'],
                                        self.plot_collections['distance'],
                                        bordertype="groupbox", title="")
        
        hv_group = self.groupPlotItems(self.plot_collections['h/v-P'],
                                        self.plot_collections['h/v-S'],
                                        bordertype="groupbox", title="")
        
        scatter_hv_tab = QTabWidget()
        scatter_hv_tab.setTabPosition(QTabWidget.East)
        scatter_hv_tab.addTab(fc_group, "fc vs A0, distance")
        scatter_hv_tab.addTab(hv_group, 'H/V')
        scatter_hv_tab.setCurrentIndex(1)
        grid_layout.addWidget(scatter_hv_tab, 0, 3, 2, 1)
        
        # Layout the component panels in a single widget and add them.
        self.setLayout(grid_layout)
        self.setContentsMargins(0, 0, 0, 0)
        self.layout().setContentsMargins(0, 0, 0, 0)
        
        # Link the x and y axis of the plot items
        self._link_widgets()

    def registerOverlapControlPanel(self, widget):
        self.overlap_control_panel = widget

        if self.overlap_control_panel.plot_manager is None:
            self.overlap_control_panel.plot_manager = self

    def controlPanel(self):
        return self.overlap_control_panel
    
    def _link_widgets(self):
        # Share x and y axis of widgets
        for comp in ['Z', 'N', 'E']:
            self.plot_collections[comp]['P'].plot_widget.setXLink("ZcompP")
            self.plot_collections[comp]['S'].plot_widget.setXLink("ZcompP")
            self.plot_collections[comp]['P'].plot_widget.setYLink("ZcompP")
            self.plot_collections[comp]['S'].plot_widget.setYLink("ZcompP")
        self.plot_collections['fc'].plot_widget.setXLink("distance")
        self.plot_collections['h/v-P'].plot_widget.setXLink("h/v-S")
        self.plot_collections['h/v-P'].plot_widget.setYLink("h/v-S")

    def setHighlightedItems(self, plot_items):
        self.highlighted_plot_items = plot_items

    def getHighlightedItems(self):
        return self.highlighted_plot_items
    
    def setHighlightedEventName(self, event_name):
        self.highlighted_event_name = event_name

    def getHighlightedEventName(self):
        return self.highlighted_event_name
    
    def toggleHighlight(self, event_name, plot_items):
        """ Toggle the highlight effect for the given event. """
        # Toggle the highlight flag
        self.is_highlighted = not self.is_highlighted

        if self.is_highlighted:
            self.highlightSpectra(event_name, plot_items)
        else:
            self.unhighlightSpectra(event_name, plot_items)

    def groupPlotItems(self, item1, item2, bordertype="frame", title=None):
        """ Create a plot item inside a QFrame and add it to the layout """
        # Create a QFrame or QGroupBox and a layout for the plot item
        if bordertype == "groupbox":
            frame = QGroupBox(title)
        else:
            frame = QFrame() 
            frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        
        layout = QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Add the plot items to the layout
        if item1:
            layout.addWidget(item1, 0, 0, 1, 1)
        
        if item2:
            layout.addWidget(item2, 1, 0, 1, 1)
        
        # Add the layout to the QFrame and add the QFrame to the layout
        frame.setLayout(layout)

        # Return the QFrame so that it can be used added to the layout
        # of the upper layer container widget
        return frame
    
    def newPlotCurveItems(self, event_name=None):
        """ Add plot items for all tags"""
        _items = {}
        for comp in ['Z', 'N', 'E']:
            _items[comp] = {}
            for phase in ['P', 'S']:
                _items[comp][phase] = \
                    self.plot_collections[comp][phase].newPlotCurveItems()
        _items['fc'] = self.plot_collections['fc'].newScatterItem(name=event_name)
        _items['A0-error'] = self.plot_collections['fc'].newErrorBarItem(name=event_name)
        _items['distance'] = self.plot_collections['distance'].newScatterItem()
        _items['h/v-P'] = self.plot_collections['h/v-P'].newPlotCurveItems()
        _items['h/v-S'] = self.plot_collections['h/v-S'].newPlotCurveItems()

        return _items

    def _windowToDecibelScale(self, window_name, window_dict):
        """ Convert the given window to log scale. """
        freq = window_dict[window_name][0]
        amplitude = window_dict[window_name][1]
        return np.log10(freq), 10 * np.log10(amplitude)
    
    def _variableToDecibelScale(self, freq, amplitude):
        """ Convert the given window to log scale. """
        return np.log10(freq), 10 * np.log10(amplitude)
    
    def _normalizeDBScale(self, frequencies, amplitudes_in_db, A0=0):
        """ Normalize the given amplitudes according to the
        normalization option. Amplitudes are in dB scale."""
        normalization = self.controlPanel().normalizeBy()
        
        if not isinstance(amplitudes_in_db, np.ndarray):
            amplitudes_in_db = np.array(amplitudes_in_db)

        if not isinstance(frequencies, np.ndarray):
            frequencies = np.array(frequencies)

        if normalization == 'none':
            return amplitudes_in_db
        
        elif normalization == 'max-log':
            try:
                true_idx = np.where((frequencies >= 0.1) & (frequencies <= 9))
                max_amp = np.max(amplitudes_in_db[true_idx])
                return amplitudes_in_db - max_amp
            except ValueError:
                pass

        elif normalization == 'max-ratio':
            try:
                true_idx = np.where((frequencies >= 0.1) & (frequencies <= 9))
                max_amp = np.max(amplitudes_in_db[true_idx])
                return amplitudes_in_db / max_amp
            except ValueError:
                pass
        
        elif normalization == 'area':
            return amplitudes_in_db - np.log10(np.sum(10**(amplitudes_in_db / 10)))
        
        elif normalization == 'zscore':
            return (amplitudes_in_db - np.mean(amplitudes_in_db)) / np.std(amplitudes_in_db)
        
        elif normalization == 'A0-correction':
            return amplitudes_in_db - A0
        
        elif normalization == 'demean':
            # amplitudes = 10**(amplitudes_in_db / 10)
            # rms = np.sqrt(np.mean(amplitudes**2))
            # corrected_amplitudes = amplitudes - rms
            # return 10 * np.log10(corrected_amplitudes)
            return amplitudes_in_db - np.mean(amplitudes_in_db)
        
        else:
            return amplitudes_in_db
        
        
    def getPen(self, event_name, pen_for='phase'):
        """ Return the pen for the current pen mode. """
        color_by = self.controlPanel().getColorBy()
        pens = self.pens[color_by]
        
        if pen_for == 'noise':
            return self.noise_pen
        
        # Return the pen if already exists in the dict
        if pen_for in pens:
            return pens[pen_for]
        
        # If pen_for is not in the dict, map it to an existing pen
        if color_by == 'uniform':    
            if pen_for in ['P', 'S']:
                pen_for = 'phase'
            return pens[pen_for]
        elif color_by == 'quality':
            quality = self.controlPanel().eventQuality(event_name)
            return pens[quality]
        elif color_by == 'type':
            event_type = self.controlPanel().eventType(event_name)
            return pens[event_type]
        elif color_by == 'phase':
            return pens[pen_for]
        elif color_by == 'distance':
            distance = self.controlPanel().eventDistance(event_name)
            if distance is None or distance < 20:
                return pens['< 20']
            elif distance < 35:
                return pens['20-35']
            elif distance < 50:
                return pens['35-50']
            elif distance < 80:
                return pens['50-80']
            elif distance < 180:
                return pens['> 80']
            
    def getHoverPen(self, event_name, pen_for='phase'):
        """ Return the pen for the current pen mode. """
        color_by = self.controlPanel().getColorBy()
        pens = self.hover_pens[color_by]

        if pen_for == 'noise':
            return self.hover_pens['phase']['noise']
        
        # Return the pen if already exists in the dict
        if pen_for in pens:
            return pens[pen_for]
        
        # If pen_for is not in the dict, map it to an existing pen
        if color_by == 'uniform':    
            if pen_for in ['P', 'S']:
                pen_for = 'phase'
            return pens[pen_for]
        elif color_by == 'quality':
            quality = self.controlPanel().eventQuality(event_name)
            return pens[quality]
        elif color_by == 'type':
            event_type = self.controlPanel().eventType(event_name)
            return pens[event_type]
        elif color_by == 'phase':
            return pens[pen_for]
        elif color_by == 'distance':
            distance = self.controlPanel().eventDistance(event_name)
            if distance is None or distance < 20:
                return pens['< 20']
            elif distance < 35:
                return pens['20-35']
            elif distance < 50:
                return pens['35-50']
            elif distance < 80:
                return pens['50-80']
            elif distance < 180:
                return pens['> 80']
        
    def setSpectraVisible(self, event_name, visible=True):
        """ Set the visibility of the spectra for the given event. """
        """ Hide the spectra for the given event. """
        # Get the plot items for the given event
        plot_items = self.controlPanel().getEventPlotItems(event_name)
        
        # Show or hide the plot items
        if plot_items:
            for comp in ['Z', 'N', 'E']:
                for phase in ['P', 'S']:
                    plot_items[comp][phase]['phase'].setVisible(visible)
                    
                    if self.controlPanel().showSeismicNoise():
                        plot_items[comp][phase]['noise'].setVisible(visible)
                    else:
                        plot_items[comp][phase]['noise'].setVisible(False)

            # Scatter plot items for fc-A0 and fc-distance
            plot_items['fc'].setVisible(visible)

            # A0/fc uncertainty plot items for fc vs A0 plot
            _show_uncert = self.plot_collections['fc'].getShowUncertainties()
            plot_items['A0-error'].setVisible(_show_uncert and visible)

            # Distance plot items
            plot_items['distance'].setVisible(visible)
            
            # H/V plot items
            plot_items['h/v-P']['phase'].setVisible(visible)
            plot_items['h/v-S']['phase'].setVisible(visible)

        else:
            logging.getLogger().error(
                "[{}] Plot items for {} are not initalized!".format(
                self.__class__.__name__, event_name))
            
    def _trimSpectra(self, freq, amp, freq_range):
        """ Trim the spectra to the given frequency range. """
        if freq_range:
            idx = np.where((freq >= freq_range[0]) & (freq <= freq_range[1]))
            return freq[idx], amp[idx]
        else:
            return freq, amp
        
    def unhighlightSpectra(self, event_name, plot_items):
        # Get the associated plot item and apply hover effect
        if plot_items is not None:
            for _comp in ['Z', 'N', 'E']:
                for _phase in ['P', 'S']:
                    for _type in ['noise', 'phase']:
                        plot_item = plot_items[_comp][_phase][_type]

                        if plot_item.isVisible():
                            colorby = self.controlPanel().getColorBy()
                            penfor = _type
                            if colorby == 'phase' and _type == 'phase':
                                penfor = _phase

                            pen = self.getPen(event_name, pen_for=penfor)
                            plot_item.setPen(pen)
                            plot_item.setZValue(plot_item.zValue() - 1)

        # Un-highlight the scatter plot as well
        if plot_items['fc']:
            plot_items['fc'].setPen(self.marker_edge_pen)
            plot_items['fc'].setZValue(plot_items['fc'].zValue() - 1)

        if plot_items['A0-error']:
            plot_items['A0-error'].setData(pen=pg.mkPen(color=(50, 50, 50, 150)))
            plot_items['A0-error'].setZValue(plot_items['A0-error'].zValue() - 1)

        if plot_items['distance']:
            plot_items['distance'].setPen(self.marker_edge_pen)
            plot_items['distance'].setZValue(plot_items['distance'].zValue() - 1)

        for _phase in ['P', 'S']:
            _key = f"h/v-{_phase}"
            colorby = self.controlPanel().getColorBy()
            pen = self.getPen(event_name, pen_for='phase')
            
            if plot_items[_key]:
                plot_items[_key]['phase'].setPen(pen)
                plot_items[_key]['phase'].setZValue(plot_items[_key]['phase'].zValue() - 1)

    def highlightSpectra(self, event_name, plot_items):
        # Get the associated plot item and apply hover effect
        if plot_items is None:
            logging.getLogger().error(
                        "[{}] Plot items for this event are not created: {}".format(
                        self.__class__.__name__, event_name))
            return

        if plot_items is not None:
            for _comp in ['Z', 'N', 'E']:
                for _phase in ['P', 'S']:
                    for _type in ['noise', 'phase']:
                        plot_item = plot_items[_comp][_phase][_type]

                        if plot_item.isVisible():
                            colorby = self.controlPanel().getColorBy()
                            penfor = _type
                            if colorby == 'phase' and _type == 'phase':
                                penfor = _phase

                            pen = self.getHoverPen(event_name, pen_for=penfor)
                            plot_item.setPen(pen)
                            plot_item.setZValue(100)

        # Highlight the scatter plot as well
        if plot_items['fc']:
            plot_items['fc'].setPen(self.marker_edge_hover_pen)
            plot_items['fc'].setZValue(100)

        if plot_items['distance']:
            plot_items['distance'].setPen(self.marker_edge_hover_pen)
            plot_items['distance'].setZValue(100)

        if plot_items['A0-error']:
            plot_items['A0-error'].setData(pen=self.marker_edge_hover_pen)
            plot_items['A0-error'].setZValue(100)

        for _phase in ['P', 'S']:
            _key = f"h/v-{_phase}"
            if plot_items[_key]:
                plot_items[_key]['phase'].setPen(self.hover_pens['uniform']['phase'])
                plot_items[_key]['phase'].setZValue(100)


    def updateAnalysis(self, results, event_name, plot_items):
        # Update the scatter plot for fc
        if results['fc'] and results['A0']:
            fc = [np.log10(results['fc'])]
            y_value = [results['A0']]
        else:
            fc = []
            y_value = []

        # pen = self.getPen(event_name=event_name, pen_for='phase')
        pen = self.marker_edge_pen
        _event_type = self.controlPanel().eventType(event_name)
        _event_quality = self.controlPanel().eventQuality(event_name)
        _distance = self.controlPanel().eventDistance(event_name)

        brush = self.brushes['type'][_event_type]
        
        # fc vs A0
        symbol, sym_size = self.symbols[_event_type]

        if event_name in KNOWN_IMPACTS:
            symbol, sym_size = self.symbols['impact']

        _dist_str = f"{round(_distance, 1)}" if _distance else "N/A"
        _tip  = f"===============\n{event_name} [{_event_type}/{_event_quality}]," +  \
            f"\nfc:{round(10**(fc[0]), 4)}, \nA0:{y_value[0]}, \nDistance:{_dist_str}"
        plot_items['fc'].setData(x=fc, y=y_value, pen=pen, brush=brush, 
                                 symbol=symbol, size=[sym_size], 
                                 data=[_tip])
        
        # A0 uncertainty for fc vs A0 plot
        _A0low = np.abs(results['A0'] - results['event_info']['A0-low'])
        _A0high = np.abs(results['event_info']['A0-high'] - results['A0'])
        
        if 'cornerfreq-low' in results['event_info']:
            _fc = results['event_info']['cornerfrequency']
            _fclow = results['event_info']['cornerfreq-low']
            _fclow = np.log10(_fc) - np.log10(_fclow)
            _fclow = np.abs(_fclow)
        else:
            _fclow = 0

        if 'cornerfreq-high' in results['event_info']:
            _fc = results['event_info']['cornerfrequency']
            _fchigh = results['event_info']['cornerfreq-high']
            _fchigh = np.log10(_fc) - np.log10(_fchigh)
            _fchigh = np.abs(_fchigh)
        else:
            _fchigh = 0

        plot_items['A0-error'].setData(x=np.asarray(fc), y=np.asarray(y_value), 
                                       pen=pen, brush=brush, beam=0.05,
                                       top=np.asarray([_A0high]), bottom=np.asarray([_A0low]),
                                       left=np.asarray([_fclow]), right=np.asarray([_fchigh]))

        # fc vs distance
        if _distance:
            plot_items['distance'].setData(x=fc, y=[_distance], pen=pen, brush=brush,
                                            symbol=symbol, size=[sym_size], 
                                            data=[_tip])
        

    def updateSpectra(self, results, event_name, plot_items, trim_spectra=None):
        """ Update the plot items with the given data. """
        # If the event plot items were not created before,
        # create them now and set back to the event object.
        if not plot_items:
            plot_items = self.newPlotCurveItems(event_name=event_name)
            self.controlPanel().setEventPlotItems(event_name, plot_items)
            
        # Results dict is in the following format:
        # results = {comp: {window: [freq, amplitude]}} where
        # comp: Z, N, E and window: noise, P, S
        # 
        # The plot_items in this class is in the following format:
        # plot_items = {comp: {phase: {tag: PlotCurveItem}}} where
        # comp: Z, N, E, phase: P, S, tag: noise, P, S, best-fit, manual-fit
            
        # Also collect the data for the H/V plot
        _h_over_v = {
            'Z': {
                'P': {'f': None, 'amp': None},
                'S': {'f': None, 'amp': None}},
            'N': {
                'P': {'f': None, 'amp': None},
                'S': {'f': None, 'amp': None}},
            'E': {
                'P': {'f': None, 'amp': None},
                'S': {'f': None, 'amp': None}}}        
        for _comp, _window in results.items():
            if _comp in ['fc', 'M0', 'A0', 'distance', 'event_info', 'h/v']:
                continue

            # Frequency axis
            f_noise = _window['noise'][0][1:]
            f_P = _window['P'][0][1:]
            f_S = _window['S'][0][1:]

            # Amplitudes
            amp_noise = _window['noise'][1][1:]
            amp_P = _window['P'][1][1:]
            amp_S = _window['S'][1][1:]

            # Collect the data for H/V (before trimming the spectra)
            _h_over_v[_comp]['P']['f'] = f_P
            _h_over_v[_comp]['P']['amp'] = amp_P
            _h_over_v[_comp]['S']['f'] = f_S
            _h_over_v[_comp]['S']['amp'] = amp_S

            # Trim the spectra and H/V curves to the given frequency range. 
            # Noise is not trimmed.
            if trim_spectra:
                # Trim spectra
                freq_range = trim_spectra[_comp]['P']
                f_P, amp_P = self._trimSpectra(f_P, amp_P, freq_range)
                
                 # Trim H/V as well
                _h_over_v[_comp]['P']['f'], _h_over_v[_comp]['P']['amp'] = \
                    self._trimSpectra(_h_over_v[_comp]['P']['f'], 
                                      _h_over_v[_comp]['P']['amp'], freq_range)
                
                freq_range = trim_spectra[_comp]['S']
                f_S, amp_S = self._trimSpectra(f_S, amp_S, freq_range)

                _h_over_v[_comp]['S']['f'], _h_over_v[_comp]['S']['amp'] = \
                    self._trimSpectra(_h_over_v[_comp]['S']['f'],
                                        _h_over_v[_comp]['S']['amp'], freq_range)
                
            # Convert to decibel scale
            noise_x, noise_y = self._variableToDecibelScale(f_noise, amp_noise)
            p_x, p_y = self._variableToDecibelScale(f_P, amp_P)
            s_x, s_y = self._variableToDecibelScale(f_S, amp_S)

            # Normalize the amplitudes according to the normalization option
            A0 = results['A0'] if results['A0'] else 0
            noise_y = self._normalizeDBScale(frequencies=f_noise, amplitudes_in_db=noise_y, A0=A0)
            p_y = self._normalizeDBScale(frequencies=f_P, amplitudes_in_db=p_y, A0=A0)
            s_y = self._normalizeDBScale(frequencies=f_S, amplitudes_in_db=s_y, A0=A0)

            # Plot P-wave to the P panel
            _pen = self.getPen(event_name=event_name, pen_for='P')
            plot_items[_comp]['P']['phase'].setData(p_x, p_y)
            plot_items[_comp]['P']['phase'].setPen(_pen)
            
            # Plot S-wave to the S panel
            _pen = self.getPen(event_name=event_name, pen_for='S')
            plot_items[_comp]['S']['phase'].setData(s_x, s_y)
            plot_items[_comp]['S']['phase'].setPen(_pen)
            
            # Set the data for the noise curves
            for _phase in ['P', 'S']:
                # Plot noise to both P and S panels. The pen for noise is always
                # the same regardless of the pen mode.
                plot_items[_comp][_phase]['noise'].setData(noise_x, noise_y)
                plot_items[_comp][_phase]['noise'].setPen(self.noise_pen)
                # Show/hide the noise curves
                plot_items[_comp][_phase]['noise'].setVisible(
                    self.controlPanel().showSeismicNoise())
                
        # Set the data for the H/V plot
        hv = self.h_over_v(_h_over_v)
        for _phase in ['P', 'S']:
            _pen = self.getPen(event_name=event_name, pen_for=_phase)
            _key = f"h/v-{_phase}"
            plot_items[_key]['phase'].setData(hv[_phase]['f'], hv[_phase]['h/v'])
            plot_items[_key]['phase'].setPen(_pen)

    def h_over_v(self, dataset):
        _return = {'P': {'f': None, 'amp': None},
                   'S': {'f': None, 'amp': None}}
        
        for phase in ['P', 'S']:
            # Amplitudes (should be already in linear 
            # scale for H/V calculation)
            z = dataset['Z'][phase]['amp']
            n = dataset['N'][phase]['amp']
            e = dataset['E'][phase]['amp']
            
            # Determine the common frequency range
            freq_z = dataset['Z'][phase]['f']
            freq_n = dataset['N'][phase]['f']
            freq_e = dataset['E'][phase]['f']
            freq = np.intersect1d(freq_z, freq_n)
            freq = np.intersect1d(freq, freq_e)

            # Filter the data to the common frequency range
            z = z[np.where(np.isin(freq_z, freq))]
            n = n[np.where(np.isin(freq_n, freq))]
            e = e[np.where(np.isin(freq_e, freq))]
            
            # Calculate the H/V by directly summing the horizontals.
            # The amplitudes are from PSDs, so they are already squared.
            hv = np.sqrt((n + e) / z)
            
            # Store the results for the phase
            _return[phase]['f'] = np.log10(freq)
            _return[phase]['h/v'] = np.log10(hv)

        return _return
        