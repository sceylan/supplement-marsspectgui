# -*- coding: utf-8 -*-
"""
The widget for plotting the spectral fitting misfits.

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5 import QtCore
from PyQt5.QtWidgets import QCheckBox, QGridLayout, QWidget, QLabel
import pyqtgraph as pg
import numpy as np
from scipy.interpolate import griddata


class SpectralMeshItemWidget(QWidget):
    def __init__(self, title=None, name=None, xlabel=None, ylabel=None):
        super().__init__()
        # Colors for plot items
        self.pens = {'noise': pg.mkPen(color=(20, 20, 20, 200), width=1),
                     'P': pg.mkPen(color=(39, 146, 245, 200), width=2),
                     'S': pg.mkPen(color=(39, 146, 245, 200), width=2),
                     'best-fit': pg.mkPen(color=(0, 200, 90, 200), width=2),
                     'manual-fit': pg.mkPen(color=(140, 22, 2, 200))}

        # Create a PlotWidget
        self.plot_widget = pg.PlotWidget(title=title, name=name)
        self.plot_widget.getAxis('bottom').setLabel(xlabel)
        self.plot_widget.getAxis('left').setLabel(ylabel)
        # self.plot_widget.getAxis('bottom').setLogMode(True)

        # Create dummy plot items for different purposes. 
        self.plot_items = {'misfit' : pg.PColorMeshItem(
            defaultPadding=0.001, colorMap=pg.colormap.get('magma')),
            'h-manualfit': pg.InfiniteLine(
                pen=pg.mkPen((140, 22, 2, 200), style=QtCore.Qt.DashLine, width=2), angle=0, 
                movable=False,  name="Manual fit"),
            'v-manualfit': pg.InfiniteLine(
                pen=pg.mkPen((140, 22, 2, 200), style=QtCore.Qt.DashLine, width=2), angle=90, 
                movable=False),

            'h-bestfit': pg.InfiniteLine(
                pen=pg.mkPen((117, 190, 117, 200), width=3), angle=0, movable=False, 
                name="Best fit"),
            'v-bestfit': pg.InfiniteLine(
                pen=pg.mkPen((0, 190, 0, 200), width=3), angle=90, movable=False),

            'tstar-uncert': pg.LinearRegionItem(
                orientation=pg.LinearRegionItem.Horizontal,
                pen=pg.mkPen('gray', width=1), 
                brush=pg.mkBrush(200, 200, 200, 40), 
                movable=False),
            'fc-uncert': pg.LinearRegionItem(
                orientation=pg.LinearRegionItem.Vertical,
                pen=pg.mkPen('gray', width=1), 
                brush=pg.mkBrush(200, 200, 200, 40), 
                movable=False)
            }
        
        # Hide the widgets by default. They will be set visible when
        # their data is updated.
        for tag in self.plot_items:
            self.plot_items[tag].setVisible(False)
            self.plot_widget.addItem(self.plot_items[tag])

        # Widgets to shade out the unused frequency ranges
        self.axvspan_items = {
            'left': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), brush=pg.mkBrush(10, 10, 10, 50), movable=False),
            'right': pg.LinearRegionItem(
                pen=pg.mkPen('gray', width=1), brush=pg.mkBrush(10, 10, 10, 50), movable=False)}
        for tag in self.axvspan_items:
            if self.axvspan_items[tag] is not None:
                self.axvspan_items[tag].setVisible(False)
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

        # # The widget where data and spectral windows come from.
        # # This is the WaveformWidget class
        # self.data_widget = None

        # The actual fitter that does the computations
        self.fitter = None
        
        self.initialSetup()
                
    def makeLegend(self):
        """ Make a legend with the plotitems used in this widget """
        self.plot_widget.addLegend(
            colCount=1, horSpacing=20, verSpacing=-8, offset=(1, 0))
        self.plot_widget.plotItem.legend.clear()

        for tag in ['h-manual-fit', 'h-best-fit']:
            item = self.plot_items[tag]
            name = self.plot_items[tag].name()
            self.plot_widget.plotItem.legend.addItem(item, name)

        # Show the checkbox to show/hide the legend
        self.legend_checkbox.setVisible(True)

    def handle_legend_checkbox(self, state):
        """ Show/hide the legend."""
        if state == QtCore.Qt.Checked:
            self.plot_widget.plotItem.legend.setVisible(True)
            self.plot_widget.plotItem.legend.setOffset((1, 0))
        else:
            self.plot_widget.plotItem.legend.setVisible(False)

    def showGrid(self, x=True, y=True, alpha=0.3):
        self.plot_widget.showGrid(x=x, y=y, alpha=alpha)

    def setTitle(self, title):
        self.plot_widget.getPlotItem().setTitle(title)

    def initialSetup(self):
        xticks = [(np.log10(i), str(i)) for i in 
                  [1/50, 1/20, 1/10, 1/5, 1/2, 
                   1, 2, 3, 4, 5, 10, 20, 30, 40, 50]]
        xminor_ticks = [(np.log10(i), str(i)) for i in 
                        [0.03, 0.04, 0.06, 0.07, 0.08, 0.09, 
                         0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9, 
                         2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9,
                         6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19]]
        
        yticks = []
        for i in [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 
                  0.1, 0.2, 0.5, 1., 2.]:
            if i < 0.01:
                yticks.append((np.log10(i), "{:.3f}".format(i)))
            else:
                yticks.append((np.log10(i), "{:.2f}".format(i)))
            
        self.plot_widget.getAxis('bottom').setTicks([xticks, xminor_ticks])        
        self.plot_widget.getAxis('left').setTicks([yticks, []])
        
        self.coordinate_update = pg.SignalProxy(
            self.plot_widget.scene().sigMouseMoved, 
            rateLimit=60, slot=self.mouse_coordinates)
    
    def mouse_coordinates(self, event):
        """ Listen to mouse move events and update the 
        coordinates label. """
        vb = self.plot_widget.plotItem.vb
        coordinates = event[0]
        if self.plot_widget.sceneBoundingRect().contains(coordinates):
            mouse_point = vb.mapSceneToView(coordinates)
            self.coord_label.setText(
                "fc: {:.3f} Hz, t*: {:.1f} s".format(
                    10.**mouse_point.x(), mouse_point.y()))
            
    def axvspan(self, fmin, fmax):
        """ Shade out the frequency ranges that are not used. """
        x = self.plot_items['noise'].getData()[0]
        x_range = [np.min(x), np.max(x)]

        if fmin > 0.01 and fmax > 0.01:
            self.axvspan_items['left'].setRegion([x_range[0], np.log10(fmin)])
            self.axvspan_items['right'].setRegion([np.log10(fmax), x_range[1]])

            if self.axvspan_items['left'].isVisible() == False:
                self.axvspan_items['left'].setVisible(True)
            if self.axvspan_items['right'].isVisible() == False:
                self.axvspan_items['right'].setVisible(True)

    def registerFitter(self, fitter):
        """ Register the fitter that does the computations."""
        self.fitter = fitter

    def registerConrolPanel(self, control_panel):
        """ Register the spectral control panel widget 
        which controls the fitting parameters."""
        self.control_panel_widget = control_panel

    # def registerDataWidget(self, data_widget):
    #     self.data_widget = data_widget

    def updateMisfit(self, log_ffcs, log_ttstars, prob, bestfit=None, 
                     manualfit=None, tstar_uncert=None, fc_uncert=None):
        minx = np.nanmin(log_ffcs)
        maxx = np.nanmax(log_ffcs)
        miny = np.nanmin(log_ttstars)
        maxy = np.nanmax(log_ttstars)

        xi, yi = np.meshgrid(np.linspace(minx, maxx, 100), 
                             np.linspace(miny, maxy, 100))
        zi = griddata((log_ffcs.flatten(), log_ttstars.flatten()), 
                      prob.flatten(), (xi, yi), method='cubic')

        # self.plot_items['misfit'].setData(log_ffcs, log_ttstars, prob[:-1,:-1])
        # Set the data for the PColorMeshItem
        self.plot_items['misfit'].setData(xi, yi, zi[:-1,:-1])
        self.plot_items['misfit'].setVisible(True)

        # Set the data for the uncertainty regions
        if tstar_uncert:
            if tstar_uncert[0] <= 0:
                tstar_uncert[0] = 0.000001
            if tstar_uncert[1] <= 0:
                tstar_uncert[1] = 0.000002
            tstar_uncert = [np.log10(tstar_uncert[0]), 
                            np.log10(tstar_uncert[1])]
            self.plot_items['tstar-uncert'].setRegion(tstar_uncert)
            self.plot_items['tstar-uncert'].setVisible(True)

        if fc_uncert:
            if fc_uncert[0] <= 0:
                fc_uncert[0] = 0.0001
            if fc_uncert[1] <= 0:
                fc_uncert[1] = 0.0002

            fc_uncert = [np.log10(fc_uncert[0]), np.log10(fc_uncert[1])]
            self.plot_items['fc-uncert'].setRegion(fc_uncert)
            self.plot_items['fc-uncert'].setVisible(True)

        if bestfit:
            self.plot_items['h-bestfit'].setValue(bestfit[1])
            self.plot_items['v-bestfit'].setValue(bestfit[0])

            self.plot_items['h-bestfit'].setVisible(True)
            self.plot_items['v-bestfit'].setVisible(True)

        if manualfit:
            self.plot_items['h-manualfit'].setValue(manualfit[1])
            self.plot_items['v-manualfit'].setValue(manualfit[0])

            self.plot_items['h-manualfit'].setVisible(True)
            self.plot_items['v-manualfit'].setVisible(True)

        self.plot_widget.setRange(xRange=[minx, maxx], 
                                  yRange=[miny, maxy], 
                                  padding= 0.001)
        