# -*- coding: utf-8 -*-
"""
The widget for plotting the spectral curves including
noise, P-wave, S-wave, manual and best fits.

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import (QWidget, QGridLayout, 
                             QFrame, QVBoxLayout, QCheckBox)
import pyqtgraph as pg
import numpy as np

class ScatterPlotCollection(QWidget):
    def __init__(self, title=None, name=None, xlabel=None, ylabel=None):
        super().__init__()
        
        # Colors for plot items
        self.pens = {'phase': pg.mkPen(color=(39, 146, 245, 200), width=2)}

        # Create a PlotWidget
        self.plot_widget = pg.PlotWidget(title=title, name=name)
        self.plot_widget.getAxis('bottom').setLabel(xlabel)
        self.plot_widget.getAxis('left').setLabel(ylabel)
        
        # Create dummy plot items for case uses. We only use
        # the objects that are useful for a particular phase. 
        self.scatter_items = []

        # List of errorbaritem objects
        self.errorbar_items = []

        layout = QGridLayout()
        layout.addWidget(self.plot_widget)

        self._show_uncert = QCheckBox("Show uncertainties")
        self._show_uncert.setCheckState(2)

        layout.addWidget(self._show_uncert, 1, 0)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.initialSetup()

        self._show_uncert.stateChanged.connect(self.showUncertainties)

        # Hide the uncertainties by default. Show the checkbox only if 
        # ErrorBarItem objects are created.
        self._show_uncert.setVisible(False)

    def getShowUncertainties(self):
        """ Return the state of the show uncertainties checkbox"""
        return self._show_uncert.checkState()
    
    def showUncertainties(self, state):
        """ Show or hide the uncertainties on the plot"""
        if state == 2:
            for item in self.errorbar_items:
                # Search for the scatter item with the same name
                for scatter_item in self.scatter_items:
                    if scatter_item.name() == item.name:
                        _item_visible = scatter_item.isVisible()
                        break
                item.setVisible(_item_visible)
        else:
            for item in self.errorbar_items:
                item.setVisible(False)

    def newScatterItem(self, name="Event", pen=None, symbol=None, size=None):
        """ 
        Create a new ScatterPlotItem add it to the plot widget.
        """
        scatter_item = pg.ScatterPlotItem(
            name=name, pen=pen, symbol=symbol, size=size, hoverable=True)
        self.scatter_items.append(scatter_item)
        self.plot_widget.addItem(scatter_item)

        return scatter_item
    
    def newErrorBarItem(self, name="Uncert.", pen=None, symbol=None, size=None):
        """ 
        Create a new ErrorBarItem and add it to the plot widget.
        """
        error_item = pg.ErrorBarItem(
            name=name, pen=pg.mkPen(color=(50, 50, 50, 150)), 
            symol=None, beam=0.2)
        self.errorbar_items.append(error_item)
        self.plot_widget.addItem(error_item)

        # Check if the name attribute already exists in the object. If not,
        # add it to the object. As of pyqtgraph 0.12.1, the name attribute
        # is not available in the ErrorBarItem object. We need to add to sync
        # the visibility of the scatter and error bar items.
        if not hasattr(error_item, 'name'):
            error_item.name = name

        # Show the uncertainties checkbox
        self._show_uncert.setVisible(True)

        return error_item
    
    def makeLegend(self):
        """ Make a legend with the plotitems used in this widget """
        pass
        # self.plot_widget.addLegend(
        #     colCount=1, offset=(1, 0))
        # self.plot_widget.plotItem.legend.clear()

        # # create a dummy error bar item for the legend
        # item = self.newErrorBarItem(name="Uncert.")
        # self.plot_widget.plotItem.legend.addItem(item, "Uncert.")
        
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
                        3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9,
                        4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9,
                        5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9,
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

    
        

    