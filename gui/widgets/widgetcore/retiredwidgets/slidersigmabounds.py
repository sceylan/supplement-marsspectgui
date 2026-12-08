# -*- coding: utf-8 -*-
"""
Widget that includes a QSlider with three handles and QLineEdit 
objects for each. The first and last handle is for lower and 
upper bounds. The middle handle is used to control actual parameter
value  

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import QWidget, QLineEdit, QLabel
from PyQt5.QtWidgets import QHBoxLayout, QGridLayout
from PyQt5 import QtCore
from PyQt5.QtCore import Qt
try:
    from .sliders import QDoubleRangeSlider
except:
    from sliders import QDoubleRangeSlider
import numpy as np


class QBoundSliderWithEdit(QWidget):
    sliderMoved = QtCore.pyqtSignal(float, float, float)
    sliderReleased = QtCore.pyqtSignal(float, float, float)

    def __init__(self, label="", scale="linear"):
        super().__init__()

        # Set the scale for the slider. It should be either 'linear' or 'log'
        self.setScale(scale)

        # This is the allowed difference from the central value if any of 
        # the minimum or maximum values are set beyond or below the value, 
        # respectively. This variable is in the fractions of the central value, 
        # so it is multiplied to set correct ranges in the slider handles.
        self.distance_from_central_value = 0.1

        # Decimal point precision for the widget
        self.precision = 1

        # Text for the tooltip to show +/- bounds
        self.label_text = label

        # Create a vertical layout
        layout = QGridLayout()

        # Create a slider with two handles
        self.slider = QDoubleRangeSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0.05, 15)
        self.slider.setValue((0.1, 5, 9))
        
        self.slider.sliderMoved.connect(self.update_text)
        # self.slider.valueChanged.connect(self.update_text)
        self.slider.sliderReleased.connect(self.handle_slider_released)

        # Create three line edit widgets for lower and upper values, and
        # the actual parameter value
        self.text_low = QLineEdit()
        self.text_high = QLineEdit()
        self.text_value = QLineEdit()
        self.label = QLabel(self.label_text)

        self.text_low.editingFinished.connect(self.update_slider)
        self.text_high.editingFinished.connect(self.update_slider)
        self.text_value.editingFinished.connect(self.update_slider)

        self.text_low.returnPressed.connect(self.handle_slider_released)
        self.text_high.returnPressed.connect(self.handle_slider_released)
        self.text_value.returnPressed.connect(self.handle_slider_released)
        
        # Initial widget values will be filled in
        self.update_text()

        # Add the slider to the layout
        layout.addWidget(self.label, 0, 0, 1, 1)
        layout.addWidget(self.slider, 1, 0, 1, 4)
        
        # Layout for the two line edits
        layout_edits = QHBoxLayout()
        layout_edits.addWidget(self.text_low)
        layout_edits.addWidget(self.text_value)
        layout_edits.addWidget(self.text_high)
        layout.addLayout(layout_edits, 0, 1, 1, 3)

        # No margins
        layout.setContentsMargins(0, 0, 0, 0)
        layout_edits.setContentsMargins(0, 0, 0, 0)

        # Set layout for the main widget
        self.setLayout(layout)

        # The previous values before each update
        self.old_values = self.value()

    def setScale(self, scale):
        """ Set the slider scale. It should be either 'linear' or 'log'"""
        if scale in ['linear', 'log']:
            self.scale = scale
        else:
            self.scale = 'linear'

    def getScale(self):
        return self.scale

    def setLabel(self, text):
        self.label_text = text
        self.label.setText(text)

    def format_float(self, number):
        return "{:.{}f}".format(number, self.precision)
        
    def setPrecision(self, precision):
        self.precision = precision

    def setDistanceFromCentralValue(self, value):
        self.distance_from_central_value = value

    def distanceFromCentralValue(self):
        return self.distance_from_central_value
    
    def actualValue(self):
        return self.slider.value()[1]
    
    def centralValue(self):
        return self.actualValue()
    
    def setCentralValue(self, value):
        current_value = list(self.slider.value())
        current_value[1] = value
        self.slider.setValue(current_value)
    
    def lowerValue(self):
        return self.slider.low()
    
    def higherValue(self):
        return self.slider.high()
    
    def setRange(self, min_value, max_value):
        self.slider.setRange(min_value, max_value)
        self.update_text()

    def getRange(self):
        return (self.slider.minimum(), self.slider.maximum())

    def value(self):
        return (self.lowerValue(), self.centralValue(), self.higherValue())
           
    def handle_slider_released(self):
        self.sliderReleased.emit(self.slider.low(), 
                                 self.actualValue(), 
                                 self.slider.high())
        
    def updateInfo(self):
        _info = "{} [-{}, +{}]".format(
            self.format_float(self.centralValue()), 
            self.format_float(abs(self.centralValue() - self.lowerValue())), 
            self.format_float(abs(self.centralValue() - self.higherValue())))
        self.setToolTip(_info)
        
    @QtCore.pyqtSlot(float, float, float)
    def setValue(self, value, minval, maxval):
        if self.getScale() == 'log':
            value = np.log10(value)
            minval = np.log10(minval)
            maxval = np.log10(maxval)
            
        self.slider.setValue((minval, value, maxval))
        self.update_text()
        
        # # Emit a signal for other widgets
        # self.sliderMoved.emit(self.slider.low() / self.multiplier, 
        #                       self.slider.high() / self.multiplier)

    @QtCore.pyqtSlot(tuple)
    def setValue(self, values):
        if self.getScale() == 'log':
            values = tuple(np.log10(values))

        self.slider.setValue(values)
        self.update_text()
        
        # # Emit a signal for other widgets
        # self.sliderMoved.emit(self.slider.low() / self.multiplier, 
        #                       self.slider.high() / self.multiplier)
        
    def update_text(self):
        # Update line edits when slider handles change
        self.text_low.setText("{}".format(
            self.format_float(self.lowerValue())))
        
        self.text_high.setText("{}".format(
            self.format_float(self.higherValue())))
        
        self.text_value.setText("{}".format(
            self.format_float(self.centralValue())))

        # Update the tooltip to show -/+ values rather than
        # the absolute.
        self.updateInfo()

    def value_check(self):
        """ Performs sanity checks for the values entered 
        in the text boxes. """
        min_value = float(self.text_low.text())
        max_value = float(self.text_high.text())
        actual_value = float(self.text_value.text())
        
        if max_value is None or max_value < actual_value:
            # If we stored the previous values, keep the difference
            # between the central and maximum. Otherwise use a 
            # fraction of the actual value.
            if self.old_values[1] and self.old_values[2]:
                diff = self.old_values[2] - self.old_values[1]
            else:
                diff = actual_value * self.distanceFromCentralValue()
            
            max_value = actual_value + diff
            self.text_high.setText("{}".format(
                self.format_float(max_value)))

        if max_value > self.getRange()[1]:
            # Maximum cannot be greater than the allowed maximum 
            self.text_high.setText("{}".format(
                self.format_float(self.getRange()[1])))

        if min_value is None or min_value > actual_value:
            # Similar to maximum value above, check the previous
            # values first.
            if self.old_values[1] and self.old_values[0]:
                diff = self.old_values[1] - self.old_values[0]
            else:
                diff = actual_value * self.distanceFromCentralValue()

            min_value = actual_value - diff
            self.text_low.setText("{}".format(
                self.format_float(min_value)))

        if min_value < self.getRange()[0]:
            # Minimum cannot be lower than the allowed range.
            self.text_low.setText("{}".format(
                self.format_float(self.getRange()[0])))
            
    def update_slider(self):
        """ Updates slider when text boxes change """
        try:
            # Perform a sanity check for the values first.
            self.value_check()

            # Get the updated/corrected values
            min_value = float(self.text_low.text())
            max_value = float(self.text_high.text())
            actual_value = float(self.text_value.text())

            # Update the slider handles
            if min_value != self.old_values[0] or \
                max_value != self.old_values[2] or \
                actual_value != self.old_values[1]:
                
                self.slider.setValue((min_value, actual_value, max_value))

                # Emit a signal for other widgets
                self.sliderMoved.emit(self.slider.low(), 
                                    self.centralValue(), 
                                    self.slider.high())
                # Also emit a sliderReleased signal
                self.handle_slider_released()

                # Update the label with +/- bounds for more information
                self.updateInfo()

                # Store the current values for the next update
                self.old_values = (min_value, actual_value, max_value)

        except ValueError:
            # Handle invalid input (non-numeric)
            pass


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    window = QBoundSliderWithEdit(scale='log')
    window.setRange(0.001, 0.2)
    window.setPrecision(3)
    window.show()
    sys.exit(app.exec_())
