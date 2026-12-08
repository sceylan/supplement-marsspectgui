# -*- coding: utf-8 -*-
"""
Widget for plotting the S/P ratio vs frequency to handle
getting a flat spectra for S/P.

Authors: Savas Ceylan, ETH Zurich
"""
from PyQt5 import QtCore
from PyQt5.QtWidgets import QCheckBox, QGridLayout, QWidget, QLabel
import pyqtgraph as pg
import numpy as np


class StoPPlotItemWidget(QWidget):
    """
    This class only manages the plots for S/P ratio vs frequency.
    It has a plot item for the offset-curve and offset itself which
    is controlled by the parameters from spectral control panel.
    """
    def __init__(self, title=None, name=None, xlabel=None, ylabel=None):
        super().__init__()

        self.mediator= None

        # Colors for plot items
        self.pens = {'P': pg.mkPen(color=(39, 146, 245, 200), width=2),
                     'offset': pg.mkPen(color=(140, 22, 2, 200), width=3),
                     'uncertainty': pg.mkPen(color=(140, 22, 2, 100), width=2),
                     'H/V-P': pg.mkPen(color=(0, 0, 0, 150), width=1),
                     'H/V-S': pg.mkPen(color=(100, 100, 100, 150), width=1)}

        # Create a PlotWidget
        self.plot_widget = pg.PlotWidget(title=title, name=name)
        self.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.getAxis('bottom').setLabel(xlabel)
        self.plot_widget.getAxis('left').setLabel(ylabel)
        self.plot_widget.setYRange(-20, 60)
                
        # Create dummy plot items for case uses. We only use
        # the objects that are useful for a particular phase. 
        self.plot_items = {
            'StoP': pg.PlotCurveItem(
                pen=self.pens['P'], name='S/P ratio', moveable=False),
            'offset': pg.InfiniteLine(
                angle=0, movable=True, name="A0 offset", 
                pen=self.pens['offset']),
            'A0-uncertainty': pg.LinearRegionItem(
                pen=self.pens['uncertainty'], orientation='horizontal',
                brush=pg.mkBrush(140, 22, 2, 30), movable=False),
            'H/V-P': pg.PlotCurveItem(
                pen=self.pens['H/V-P'], name='H/V, P', moveable=False),
            'H/V-S': pg.PlotCurveItem(
                pen=self.pens['H/V-S'], name='H/V, S', moveable=False)}
        
        for tag in ['StoP', 'A0-uncertainty', 'offset']:
            # Add the offset item after the A0-uncertainty item
            # so that it is on the top for zorder.
            self.plot_items[tag].setVisible(True)
            self.plot_widget.addItem(self.plot_items[tag])
        
        # Right hand side for H/V plots
        self.twinx()   
        for tag in ['H/V-P', 'H/V-S']:
            self.plot_items[tag].setVisible(True)
            self.p2.addItem(self.plot_items[tag])

        # Add a constant non-movable zero line
        zero_line = pg.InfiniteLine(
            angle=0, movable=False, pen=pg.mkPen(color='k', width=2))
        self.plot_widget.addItem(zero_line)

        # Widgets to shade out the unused frequency ranges
        self.axvspan_items = {
            'left': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), 
                brush=pg.mkBrush(10, 10, 10, 30), 
                movable=False),
            'right': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), 
                brush=pg.mkBrush(10, 10, 10, 30), 
                movable=False)}
        for tag in self.axvspan_items:
            if self.axvspan_items[tag] is not None:
                self.axvspan_items[tag].setVisible(True)
                self.plot_widget.addItem(self.axvspan_items[tag])

        # Set up layout
        layout = QGridLayout()
        layout.addWidget(self.plot_widget, 0, 0, 1, 2)
        self.setLayout(layout)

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

        # The widget that controls the parameters for spectral fitting.
        # This is the SpectraFittingPanel class
        self.control_panel_widget = None

        # The widget where data and spectral windows come from.
        # This is the WaveformWidget class
        self.data_widget = None

        # The actual fitter that does the computations
        self.fitter = None
        
        # Add a legend
        self.makeLegend()

        self.initialSetup()
        # self.plot_widget.sigRangeChanged.connect(self.axvspan)
        
    def makeLegend(self):
        """
        Make a legend with the plotitems used in this widget.
        The offset InfiniteLine cannot be represented properly.
        Therefore, I add a dummy line with the same pen.
        """
        self.plot_widget.addLegend(
            colCount=1, horSpacing=20, verSpacing=-5, offset=(1, 1))
        self.plot_widget.plotItem.legend.clear()

        for tag in ['StoP', 'H/V-P', 'H/V-S']:
            item = self.plot_items[tag]
            name = self.plot_items[tag].name()
            self.plot_widget.plotItem.legend.addItem(item, name)
        
        # # Add a dummy item for the offset. The InFiniteLine cannot be
        # # represented properly in the legend. 
        # temp_item = pg.PlotCurveItem(pen=self.pens['offset'])
        # self.plot_widget.plotItem.legend.addItem(temp_item, "Offset")

        # Show the checkbox to show/hide the legend
        self.legend_checkbox.setVisible(True)

    def handle_legend_checkbox(self, state):
        if state == QtCore.Qt.Checked:
            self.plot_widget.plotItem.legend.setVisible(True)
            self.plot_widget.plotItem.legend.setOffset((1, 1))
        else:
            self.plot_widget.plotItem.legend.setVisible(False)

    def twinx(self):
        """Create a secondary axis for H/V"""
        self.p2 = pg.ViewBox()
        p1 = self.plot_widget.plotItem
        
        p1.showAxis('right')
        p1.scene().addItem(self.p2)
        p1.getAxis('right').linkToView(self.p2)
        p1.getAxis('right').setGrid(False)
        self.p2.setXLink(p1)
        p1.getAxis('right').setLabel('H/V')

        vb = self.plot_widget.plotItem.vb
        vb.sigResized.connect(self.updateViews)

    def updateViews(self):
        # view has resized; update auxiliary views to match
        p1 = self.plot_widget.plotItem
        self.p2.setGeometry(p1.vb.sceneBoundingRect())
    
        # need to re-update linked axes since this was called
        # incorrectly while views had different shapes.
        # (probably this should be handled in ViewBox.resizeEvent)
        self.p2.linkedViewChanged(p1.vb, self.p2.XAxis)

    def registerMediator(self, mediator):
        self.mediator = mediator

    def connectAllSignals(self):
        self.plot_items['offset'].sigPositionChangeFinished.connect(
            self.handle_stop_offset_moved)
        
    def disconnectAllSignals(self):
        try:
            self.plot_items['offset'].sigPositionChangeFinished.disconnect(
                self.handle_stop_offset_moved)
        except:
            pass
        
    def handle_stop_offset_moved(self):
        self.mediator.handle_stop_offset_moved(self)
            
    def handle_stop_offset_moving(self):
        self.mediator.handle_stop_offset_moving(self)

    def showGrid(self, x=True, y=True, alpha=0.3):
        self.plot_widget.plotItem.showGrid(x=x, y=y, alpha=alpha)

    def setTitle(self, title):
        self.plot_widget.getPlotItem().setTitle(title)
    
    def mouse_coordinates(self, event):
        vb = self.plot_widget.plotItem.vb
        coordinates = event[0]
        if self.plot_widget.sceneBoundingRect().contains(coordinates):
            mouse_point = vb.mapSceneToView(coordinates)
            self.coord_label.setText(
                "{:.3f} Hz, {:.1f} dB".format(
                    10.**mouse_point.x(), mouse_point.y()))
            
    def initialSetup(self):
        # Set the ticks for the bottom (frequency) axis
        # The ticks are in log10 scale to mimic the log axis
        ticks = [(np.log10(i), str(i)) for i in 
                 [1/50, 1/20, 1/10, 1/5, 1/2, 
                  1, 2, 3, 4, 5, 10, 20, 30, 40, 50]]
        minor_ticks = [(np.log10(i), str(i)) for i in 
                       [0.03, 0.04, 0.06, 0.07, 0.08, 0.09, 
                        0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9, 
                        2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9,
                        6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19]]
        
        self.plot_widget.getAxis('bottom').setTicks([ticks, minor_ticks])

        # Set ticks for the right hand side (H/V) axis
        # Save as frequency, the y-ticks are in log10 scale so this now
        # a log-log plot
        ticks = [(np.log10(i), str(i)) for i in 
                 [1/100, 1/50, 1/20, 1/10, 1/5, 1/2, 
                  1, 2, 3, 4, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90,
                  100, 200, 300, 400, 500, 600, 700, 800, 900]]
        minor_ticks = [(np.log10(i), str(i)) for i in 
                       [0.03, 0.04, 0.06, 0.07, 0.08, 0.09, 
                        0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9, 
                        1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5,
                        6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19,
                        25, 35, 45, 55, 65, 75, 85, 95,
                        150, 250, 350, 450, 550, 650, 750, 850, 950]]
        
        self.plot_widget.getAxis('right').setTicks([ticks, minor_ticks])

        # Connect the mouse coordinates to a label
        self.coordinate_update = pg.SignalProxy(
            self.plot_widget.scene().sigMouseMoved, 
            rateLimit=60, slot=self.mouse_coordinates)
        
        # Connect the offset line to uncertainty region so that
        # they move together
        self.plot_items['offset'].sigPositionChanged.connect(
            self.handle_stop_offset_moving)
        
        self.connectAllSignals()

    def h_over_v_for_P(self, frequency, h_over_v):
        self.plot_items['H/V-P'].setData(frequency, h_over_v)
        
        # if not self.plot_items['H/V-P'].isVisible():
        #      self.plot_items['H/V-P'].setVisible(True)

    def h_over_v_for_S(self, frequency, h_over_v):
        self.plot_items['H/V-S'].setData(frequency, h_over_v)
        
        # if not self.plot_items['H/V-S'].isVisible():
        #      self.plot_items['H/V-S'].setVisible(True)

    def axvspan(self, fmin, fmax):
        x = self.plot_items['StoP'].getData()[0]
        x_range = [np.min(x), np.max(x)]

        if fmin > 0.01 and fmax > 0.01:
            self.axvspan_items['left'].setRegion([x_range[0], np.log10(fmin)])
            self.axvspan_items['right'].setRegion([np.log10(fmax), x_range[1]])

            if self.axvspan_items['left'].isVisible() == False:
                self.axvspan_items['left'].setVisible(True)
            if self.axvspan_items['right'].isVisible() == False:
                self.axvspan_items['right'].setVisible(True)

    def update(self, x, y, offset, uncertainty=None):
        self.plot_items['StoP'].setData(x, y)
        
        # if not self.plot_items['StoP'].isVisible():
        #     self.plot_items['StoP'].setVisible(True)
            
        # Plot the A0 offset
        self.plot_items['offset'].setValue(offset)
        
        # if not self.plot_items['offset'].isVisible():
        #     self.plot_items['offset'].setVisible(True)

        # If uncertainty is not None, plot it
        if uncertainty is not None:
            self.plot_items['A0-uncertainty'].setRegion(uncertainty)
            
            # if not self.plot_items['A0-uncertainty'].isVisible():
            #     self.plot_items['A0-uncertainty'].setVisible(True)

        self.plot_widget.setLimits(yMin=-50, yMax=100)
