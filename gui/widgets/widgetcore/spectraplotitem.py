# -*- coding: utf-8 -*-
"""
The widget for plotting the spectral curves including
noise, P-wave, S-wave, manual and best fits.

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5 import QtCore
from PyQt5.QtWidgets import QCheckBox, QGridLayout, QWidget, QLabel
import pyqtgraph as pg
import numpy as np

class SpectralPlotItemWidget(QWidget):
    def __init__(self, title=None, name=None, xlabel=None, ylabel=None):
        super().__init__()
        # Spectral mediator
        self.mediator = None

        # The widget that controls the parameters for spectral fitting.
        # This is the SpectraFittingPanel class
        self.control_panel_widget = None

        # # The widget where data and spectral windows come from.
        # # This is the WaveformWidget class
        # self.data_widget = None

        # The actual fitter that does the computations
        self.fitter = None

        # Colors for plot items
        self.pens = {'noise': pg.mkPen(color=(20, 20, 20, 200), width=1),
                     'uncert': pg.mkPen(color=(20, 20, 20, 100), width=1),
                     'phase': pg.mkPen(color=(39, 146, 245, 200), width=2),
                     'noise-high': pg.mkPen(color=(20, 20, 20, 100), width=1),
                     'phase-high': pg.mkPen(color=(39, 146, 245, 100), width=2),
                     'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3),
                     'manual-fit': pg.mkPen(color=(140, 22, 2, 200), width=2)}

        # Create a PlotWidget
        self.plot_widget = pg.PlotWidget(title=title, name=name)
        self.plot_widget.getAxis('bottom').setLabel(xlabel)
        self.plot_widget.getAxis('left').setLabel(ylabel)
        
        # Create dummy plot items for case uses. We only use
        # the objects that are useful for a particular phase. 
        self.plot_items = {
            'noise': pg.PlotCurveItem(
                pen=self.pens['noise'], name="Noise"), 
            'phase': pg.PlotCurveItem(
                pen=self.pens['phase'], name="Phase"),
            'phase-high': pg.PlotCurveItem(
                pen=self.pens['phase-high'], name="Phase, high sps"),
            'noise-high': pg.PlotCurveItem(
                pen=self.pens['noise-high'], name="Noise, high sps"), 
            'best-fit': pg.PlotCurveItem(
                pen=self.pens['best-fit'], name="Best fit"),
            'manual-fit': pg.PlotCurveItem(
                pen=self.pens['manual-fit'], name="Manual fit"),
            'uncertainty': None,
            'uncert1': pg.PlotCurveItem(pen=self.pens['uncert']),
            'uncert2': pg.PlotCurveItem(pen=self.pens['uncert'])}
        
        # Set the FillBetweenItem now; not possible above
        self.plot_items['uncertainty'] = pg.FillBetweenItem(
            self.plot_items['uncert1'], self.plot_items['uncert2'],
            pen=pg.mkPen(190, 40, 0, 80), brush=pg.mkBrush(190, 40, 0, 30))
        
        for tag in self.plot_items:
            # All plot items are non-visible initially
            self.plot_items[tag].setVisible(True)

            # Instead of a legend, use tooltips to save space. For this,
            # we need to allow the object to accept mouse hover events.
            self.plot_items[tag].setAcceptHoverEvents(True)

            # Add the item to the plot widget
            self.plot_widget.addItem(self.plot_items[tag])

        # Widgets to shade out the unused frequency ranges
        self.axvspan_items = {
            'left': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), brush=pg.mkBrush(10, 10, 30, 30), 
                movable=False, swapMode="sort"),
            'right': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), brush=pg.mkBrush(10, 10, 30, 30), 
                movable=True, swapMode="sort")}
        for tag in self.axvspan_items:
            if self.axvspan_items[tag] is not None:
                self.axvspan_items[tag].setVisible(True)
                self.axvspan_items[tag].sigRegionChangeFinished.connect(
                    self.handle_region_change)
                self.plot_widget.addItem(self.axvspan_items[tag])
        
        # Set up layout
        layout = QGridLayout()
        layout.addWidget(self.plot_widget, 0, 0, 1, 2)
        self.setLayout(layout)

        # Label for reporting the mouse position in data coordinates
        self.coord_label = QLabel("")
        layout.addWidget(self.coord_label, 1, 0, 1, 1)

        # Check box for showing/hiding the legend which is initially 
        # not visible. it will be shown if a legend item is added.
        self.legend_checkbox = QCheckBox("Show legend")
        self.legend_checkbox.setVisible(False)
        self.legend_checkbox.setChecked(True)
        self.legend_checkbox.setLayoutDirection(QtCore.Qt.RightToLeft)
        self.legend_checkbox.stateChanged.connect(self.handle_legend_checkbox)
        layout.addWidget(self.legend_checkbox, 1, 1, 1, 1)

        self.initialSetup()
        # self.plot_widget.sigRangeChanged.connect(self.axvspan)

    def makeLegend(self):
        """ Make a legend with the plotitems used in this widget """
        self.plot_widget.addLegend(
            colCount=1, horSpacing=20, verSpacing=-8, offset=(1, 0))
        self.plot_widget.plotItem.legend.clear()

        for tag in ['noise', 'noise-high', 'phase', 'phase-high', 
                    'best-fit', 'manual-fit']:
            item = self.plot_items[tag]
            name = self.plot_items[tag].name()
            self.plot_widget.plotItem.legend.addItem(item, name)

        # Show the checkbox to show/hide the legend
        self.legend_checkbox.setVisible(True)

    def isCurveVisible(self, key):
        return self.plot_items[key].isVisible()
        
    def handle_legend_clicked(self, key, is_visible):
        """ 
        Handles to show/hide the plot items when the legend is clicked. 
        For us, this is only valid for uncertainty plot items. 
        Those are not in the legend, and shoud be hidden when the
        manual fit shown/hidden. 
        """
        if key in ['P', 'S']:
            key = 'phase'
        if key in ['P-high', 'S-high']:
            key = 'phase-high'

        if key == 'manual-fit':
            self.plot_items['manual-fit'].setVisible(is_visible)
            self.plot_items['uncertainty'].setVisible(is_visible)
            self.plot_items['uncert1'].setVisible(is_visible)
            self.plot_items['uncert2'].setVisible(is_visible)
        elif key == 'best-fit':
            self.plot_items['best-fit'].setVisible(is_visible)
        elif key == 'noise':
            self.plot_items['noise'].setVisible(is_visible)
        elif key == 'noise-high':
            self.plot_items['noise-high'].setVisible(is_visible)
        elif key == 'phase':
            self.plot_items['phase'].setVisible(is_visible)
        elif key == 'phase-high':
            self.plot_items['phase-high'].setVisible(is_visible)


    def handle_legend_checkbox(self, state):
        if state == QtCore.Qt.Checked:
            self.plot_widget.plotItem.legend.setVisible(True)
            self.plot_widget.plotItem.legend.setOffset((1, 0))
        else:
            self.plot_widget.plotItem.legend.setVisible(False)

    def connectAllSignals(self):
        for tag in self.axvspan_items:
            if self.axvspan_items[tag] is not None:
                self.axvspan_items[tag].sigRegionChangeFinished.connect(
                    self.handle_region_change)
                
    def disconnectAllSignals(self):
        for tag in self.axvspan_items:
            if self.axvspan_items[tag] is not None:
                self.axvspan_items[tag].sigRegionChangeFinished.disconnect(
                        self.handle_region_change)
            
    def setRegionsMovable(self, value):
        # Only inner edges should be able to move. The others are 
        # disabled by default with movable=False above.
        self.axvspan_items['left'].lines[1].setMovable(value)
        self.axvspan_items['right'].lines[0].setMovable(value)

    def registerSpectralMediator(self, mediator):
        self.mediator = mediator

    def getLeftVSpanRange(self):
        region = self.axvspan_items['left'].getRegion()
        return (10**region[0], 10**region[1])
    
    def getRightVSpanRange(self):
        region = self.axvspan_items['right'].getRegion()
        return (10**region[0], 10**region[1])
    
    def handle_region_change(self):
        if self.mediator:
            self.mediator.handle_frequency_ranges_changed(
                source_widget=self)

    def showHighSPSPlotItems(self, show=True):
        for tag in ['noise-high', 'phase-high']:
            item = self.plot_items[tag]
            item.setVisible(show)

    def showGrid(self, x=True, y=True, alpha=0.3):
        self.plot_widget.showGrid(x=x, y=y, alpha=alpha)

    def setTitle(self, title):
        self.plot_widget.getPlotItem().setTitle(title)

    def initialSetup(self):
        # Set the tick marks
        ticks = [(np.log10(i), str(i)) for i in 
                 [1/50, 1/20, 1/10, 1/5, 1/2, 
                  1, 2, 3, 4, 5, 10, 20, 30, 40, 50]]
        minor_ticks = [(np.log10(i), str(i)) for i in 
                       [0.03, 0.04, 0.06, 0.07, 0.08, 0.09, 
                        0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9, 
                        2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9,
                        6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19]]
        
        self.plot_widget.getAxis('bottom').setTicks([ticks, minor_ticks])

        # Set initial X-limits
        self.plot_widget.setXRange(np.log10(0.05), np.log10(20))

        # Connect the signal for reporting the x/y coordinates 
        self.coordinate_update = pg.SignalProxy(
            self.plot_widget.scene().sigMouseMoved, 
            rateLimit=60, slot=self.mouse_coordinates)

    
    def mouse_coordinates(self, event):
        vb = self.plot_widget.plotItem.vb
        coordinates = event[0]
        if self.plot_widget.sceneBoundingRect().contains(coordinates):
            mouse_point = vb.mapSceneToView(coordinates)
            self.coord_label.setText(
                "{:.3f} Hz, {:.1f} dB".format(
                    10.**mouse_point.x(), mouse_point.y()))
            
    def axvspan(self, fmin, fmax):
        """ Adjusts the frequency ranges on the left and right hand-sides"""
        x = self.plot_items['noise'].getData()[0]
        x_range = [np.min(x), np.max(x)]

        if fmin > 0.01 and fmax > 0.01:
            # Set the left and right hand-side widgets. The frequencies
            # need to be in log10 scale due to the pseudo log-scale of 
            # the axes. 
            self.axvspan_items['left'].setRegion(
                [x_range[0], np.log10(fmin)])

            # Fix the upper limit to 50 Hz, not to the maximum of the 
            # frequency range. This allows the user to set the upper
            # frequency limit above the Nyquist (mostly 10 Hz). 
            self.axvspan_items['right'].setRegion(
                [np.log10(fmax), np.log10(50)])
            # self.axvspan_items['right'].setRegion(
            #     [np.log10(fmax), x_range[1]])
            
            # Make the widgets visible if already not.
            if self.axvspan_items['left'].isVisible() == False:
                self.axvspan_items['left'].setVisible(True)

            if self.axvspan_items['right'].isVisible() == False:
                self.axvspan_items['right'].setVisible(True)

    def uncertainty(self, fmin, ymin, fmax, ymax):
        """ 
        Plot the uncertainty of the fit depending on the user defined
        ranges for t*, A0, fc and S/P 
        """
        # The PlotItems for the upper and lower bounds
        curve1 = self.plot_items['uncert1']
        curve2 = self.plot_items['uncert2']

        # Set their data
        curve1.setData(fmin, ymin)
        curve2.setData(fmax, ymax)

        # # Set visible, if not
        # if self.plot_items['uncertainty'].isVisible() == False:
        #     self.plot_items['uncertainty'].setVisible(True)

    def registerFitter(self, fitter):
        self.fitter = fitter

    def registerConrolPanel(self, control_panel):
        self.control_panel_widget = control_panel

    # def registerDataWidget(self, data_widget):
    #     self.data_widget = data_widget

    def update(self, plot_item_tag, x, y):
        """ 
        Update the plot item with the given data. The
        plot item is specified with the plot_item_tag. 
        """
        if plot_item_tag in ['P', 'S']:
            plot_item_tag = 'phase'
        if plot_item_tag in ['P-high', 'S-high']:
            plot_item_tag = 'phase-high'

        self.plot_items[plot_item_tag].setData(x, y)

        # If no data is available, hide the plot item
        if len(x) == 0 or len(y) == 0:
            self.plot_items[plot_item_tag].setVisible(False)

        # # Otherwise, show it if it is not visible to avoid
        # # unnecessary calls to setVisible and rendering.
        # else:    
        #     if not self.plot_items[plot_item_tag].isVisible():
        #         self.plot_items[plot_item_tag].setVisible(True)
