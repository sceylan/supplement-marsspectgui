# -*- coding: utf-8 -*-
"""
The widget for plotting the spectral curves including
noise, P-wave, S-wave, manual and best fits.

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import (QWidget, QGridLayout, 
                             QFrame, QVBoxLayout)
import pyqtgraph as pg
import numpy as np

class OverlapPlotCollection(QWidget):
    def __init__(self, title=None, name=None, xlabel=None, ylabel=None):
        super().__init__()
        
        # Colors for plot items
        self.pens = {'noise': pg.mkPen(color=(20, 20, 20, 200), width=1),
                     'phase': pg.mkPen(color=(39, 146, 245, 200), width=2),
                     'best-fit': pg.mkPen(color=(0, 80, 0, 200), width=3)}

        # Create a PlotWidget
        self.plot_widget = pg.PlotWidget(title=title, name=name)
        self.plot_widget.getAxis('bottom').setLabel(xlabel)
        self.plot_widget.getAxis('left').setLabel(ylabel)
        
        # Create dummy plot items for case uses. We only use
        # the objects that are useful for a particular phase. 
        self.curve_items = {'noise': [], 'phase': [], 'phase-with-noise': [],
                            'best-fit': [], 'manual-fit': []}
        
        layout = QGridLayout()
        layout.addWidget(self.plot_widget)
        self.setLayout(layout)
        self.initialSetup()
        

    def newPlotCurveItems(self):
        """ Add plot items for all tags"""
        item_dict = {
            'noise': pg.PlotCurveItem(
                pen=self.pens['noise'], name="Noise", hoverable=True), 
            'phase': pg.PlotCurveItem(
                pen=self.pens['phase'], name="Phase", hoverable=True),
            'phase-with-noise': pg.PlotCurveItem(
                pen=self.pens['phase'], name="", hoverable=True),
            'best-fit': pg.PlotCurveItem(
                pen=self.pens['best-fit'], name="Best fit", hoverable=True)}

        for key, curve in item_dict.items():
            self.curve_items[key].append(curve)
            self.plot_widget.addItem(curve)

        return item_dict
    
    def makeLegend(self):
        """ Make a legend with the plotitems used in this widget """
        pass

    def connectAllSignals(self):
        pass
                
    def disconnectAllSignals(self):
        pass
                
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
            # self.coord_label.setText(
            #     "{:.3f} Hz, {:.1f} dB".format(
            #         10.**mouse_point.x(), mouse_point.y()))
            
    def axvspan(self, fmin, fmax):
        x = self.curve_items['noise'].getData()[0]
        x_range = [np.min(x), np.max(x)]

        if fmin > 0.01 and fmax > 0.01:
            # Set the left and right hand-side widgets. The frequencies
            # need to in log10 scale due to the pseudo log-scale of the
            # axes. 
            self.axvspan_items['left'].setRegion([x_range[0], np.log10(fmin)])
            self.axvspan_items['right'].setRegion([np.log10(fmax), x_range[1]])

            # Make the widgets visible if already not.
            if self.axvspan_items['left'].isVisible() == False:
                self.axvspan_items['left'].setVisible(True)

            if self.axvspan_items['right'].isVisible() == False:
                self.axvspan_items['right'].setVisible(True)

    
        

    