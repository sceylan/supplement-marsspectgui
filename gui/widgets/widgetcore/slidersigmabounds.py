# -*- coding: utf-8 -*-
"""
Widget that includes three QDoubleSliders and QLineEdit objects 
for controlling a central value and its upper and lower bounds.
"""

from PyQt5.QtWidgets import QWidget, QLineEdit, QLabel
from PyQt5.QtWidgets import QSlider, QGridLayout
from PyQt5 import QtCore
from PyQt5.QtCore import Qt
try:
    from .sliders import QDoubleRangeSlider, QDoubleSlider
except:
    from sliders import QDoubleRangeSlider, QDoubleSlider
import numpy as np

class CustomLineEdit(QLineEdit):
    """ 
    Custom line edit widget that emits a returnPressed signal only
    when the return key is pressed. The default QLineEdit emits the
    editingFinished signal as well, which causes the slider to update
    and emit the sliderMoved signal twice.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def event(self, event):
        """ Eliminate editingFinished signal when enter is pressed. """
        if event.type() == event.KeyPress and \
            event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.returnPressed.emit()  
            return True  
        return super().event(event)
    

class QBoundSliderWithEdit(QWidget):
    sliderMoved = QtCore.pyqtSignal(float, float, float)
    sliderReleased = QtCore.pyqtSignal(float, float, float)

    def __init__(self, label="", scale="linear"):
        super().__init__()

        # Maximum decimal point precision
        self.precision = 5

        # Linear or log scale
        self.scale = scale

        layout = QGridLayout()
        self.label_text = label
        self.slider = QDoubleSlider(Qt.Orientation.Horizontal)
        self.lower_slider = QDoubleSlider(Qt.Orientation.Horizontal)
        self.upper_slider = QDoubleSlider(Qt.Orientation.Horizontal)
        self.lower_slider.setInvertedAppearance(True)

        self.slider.setSingleStep(0.00001)
        self.lower_slider.setSingleStep(0.00001)
        self.upper_slider.setSingleStep(0.00001)

        self.slider.sliderMoved.connect(self.update_text)
        self.lower_slider.sliderMoved.connect(self.update_text)
        self.upper_slider.sliderMoved.connect(self.update_text)

        self.slider.valueChanged.connect(self.update_text)
        self.lower_slider.valueChanged.connect(self.update_text)
        self.upper_slider.valueChanged.connect(self.update_text)
        
        self.slider.sliderReleased.connect(self.handle_slider_released)
        self.lower_slider.sliderReleased.connect(self.handle_slider_released)
        self.upper_slider.sliderReleased.connect(self.handle_slider_released)

        self.text_low = CustomLineEdit()
        self.text_high = CustomLineEdit()
        self.text_value = CustomLineEdit()

        self.label = QLabel(self.label_text)
        self.report_label = QLabel("")

        self.connect_line_edits()

        layout.addWidget(self.label, 0, 0, 1, 1)
        layout.addWidget(QLabel(""), 0, 1, 1, 1)
        layout.addWidget(self.report_label, 0, 2, 1, 3)

        layout.addWidget(self.text_value, 1, 0, 1, 1)
        layout.addWidget(QLabel(" -/+ "), 1, 1, 1, 1)
        layout.addWidget(self.text_low, 1, 2, 1, 1)
        layout.addWidget(self.text_high, 1, 3, 1, 1)
        
        layout.addWidget(self.slider, 2, 0, 1, 1)
        layout.addWidget(QLabel(""), 2, 1, 1, 1)
        layout.addWidget(self.lower_slider, 2, 2, 1, 1)
        layout.addWidget(self.upper_slider, 2, 3, 1, 1)

        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # Store the old values to prevent unnecessary method calls
        self.old_values = self.value()

        # Initial update of the text
        self.updateInfo()

    def setScale(self, scale="linear"):
        """ Set the scale of the slider. Possible values are 'linear' and 'log'. """
        self.scale = scale

    def isLogScale(self):
        """ Check if the scale is logarithmic."""
        return self.scale == "log"

    def disconnect_line_edits(self):
        """ Disconnect the line edits to prevent infinite messaging loop."""
        for _w in (self.text_low, self.text_high, self.text_value):
            try:
                _w.editingFinished.disconnect(self.update_slider)
            except:
                pass

            try:
                _w.returnPressed.disconnect(self.update_slider)
            except:
                pass

    def connect_line_edits(self):
        """ Connect the line edits to the update_slider method."""
        self.text_low.editingFinished.connect(self.update_slider)
        self.text_high.editingFinished.connect(self.update_slider)
        self.text_value.editingFinished.connect(self.update_slider)

        self.text_low.returnPressed.connect(self.update_slider)
        self.text_high.returnPressed.connect(self.update_slider)
        self.text_value.returnPressed.connect(self.update_slider)

    def setLabel(self, text):
        """ Set the label text for the variable that is being represented."""
        self.label_text = text
        self.label.setText(text)

    def format_float(self, number):
        """ Format the float number to a string with the set precision."""
        return "{:.{}f}".format(number, self.precision)

    def setPrecision(self, precision):
        """ Set the precision of the slider values."""
        self.precision = precision
        
        # Update the sliders' step size to match the precision
        self.slider.setSingleStep(10 ** -precision)
        self.lower_slider.setSingleStep(10 ** -(precision+1))
        self.upper_slider.setSingleStep(10 ** -(precision+1))

    def actualValue(self):
        return self.centralValue()
    
    def centralValue(self):
        if self.isLogScale():
            return 10 ** self.slider.value()
        else:
            return self.slider.value()
    
    def lowerValue(self):
        if self.isLogScale():
            _lower = 10 ** self.lower_slider.value()
        else:
            _lower = self.lower_slider.value()
        return self.centralValue() - _lower
    
    def upperValue(self):
        if self.isLogScale():
            _upper = 10 ** self.upper_slider.value()
        else:
            _upper = self.upper_slider.value()
        return self.centralValue() + _upper
    
    def setRange(self, min_value, max_value):
        # Prevent zero range
        if min_value == max_value:
            max_value += 1e-10

        if self.isLogScale():
            min_value = np.log10(max(min_value, 1e-20))
            max_value = np.log10(max(max_value, 1e-20))
        
        self.slider.setRange(min_value, max_value)
        
    def setUncertaintyRange(self, min_value, max_value):
        """ 
        Set the range of the lower and upper sliders for bounds.
        The bounds should always be positive, so the absolute values 
        are taken.
        """
        min_value = np.abs(min_value)
        max_value = np.abs(max_value)
        
        if self.isLogScale():
            min_value = np.log10(max(min_value, 10 ** -(self.precision + 1)))
            max_value = np.log10(max(max_value, 10 ** -(self.precision + 1)))

            # This is a pseudo-zero value for the log scale. I add 0.75 to the
            # precision in order not to waste slider range while scrolling. 
            # This way, the slider will not be stuck at the zero value until 
            # it is dragged half the range.
            _pseudo_zero = np.log10(10 ** -(self.precision + 0.75))

            self.lower_slider.setRange(_pseudo_zero, min_value)
            self.upper_slider.setRange(_pseudo_zero, max_value)

        else:
            self.lower_slider.setRange(0, min_value)
            self.upper_slider.setRange(0, max_value)
        
    def getRange(self):
        """ Return the range of the slider for the central value."""
        return (self.slider.minimum(), self.slider.maximum())
                
    def value(self):
        """ Return the values of the sliders in order (lower, central, upper)."""
        return (self.lowerValue(), self.centralValue(), self.upperValue())

    def handle_slider_released(self):
        # Update line edit with the final values as the slider
        # handles are released.
        self.update_text()

        # Emit a signal for other widgets
        self.sliderReleased.emit(
            self.lowerValue(), self.centralValue(), self.upperValue())

    def updateInfo(self):
        _info = "{}, range: [{}, {}]".format(
            self.format_float(self.centralValue()), 
            self.format_float(self.lowerValue()), 
            self.format_float(self.upperValue()))
        self.report_label.setText(_info)
        
    def setValue(self, values):
        """ 
        Set the values of the sliders. 
        IMPORTANT: The values are absolute, not relative. The error values 
        are recalculated here and then assigned to the sliders that control 
        the bounds. Pay attention to the order and the sign of the values.
        """
        # Disconnect line edits to prevent infinite loop
        self.disconnect_line_edits()

        # The values passed to this method are absolute, not the relative to
        # the central value. The errors needs to be recalculated. 
        values = list(values)
        values[0] = values[1] - values[0]
        values[2] = values[2] - values[1] 

        # Set the slider positions if the scale is logarithmic
        if self.isLogScale():
            # This is in log-scale. Avoid zero values.
            if values[0] == 0:
                values[0] = 1e-10
            if values[2] == 0:
                values[2] = 1e-10 

            self.lower_slider.setValue(np.log10(values[0]))
            self.upper_slider.setValue(np.log10(values[2]))
            self.slider.setValue(np.log10(values[1]))
        else:
            # Set the values of the sliders
            self.slider.setValue(values[1])
            self.lower_slider.setValue(values[0])
            self.upper_slider.setValue(values[2])    
        
        # Update the label with new bounds
        self.update_text()
        
        # Connect the line edits back
        self.connect_line_edits()

    def update_text(self):
        _lower = self.lower_slider.value()
        if self.isLogScale():
            _lower = 10 ** _lower
        self.text_low.setText("{}".format(self.format_float(_lower)))

        _upper = self.upper_slider.value()
        if self.isLogScale():
            _upper = 10 ** _upper
        self.text_high.setText("{}".format(self.format_float(_upper)))

        _value = self.slider.value()
        if self.isLogScale():
            _value = 10 ** _value
        self.text_value.setText("{}".format(self.format_float(_value)))

        self.updateInfo()

    def update_slider(self):
        self.disconnect_line_edits()
        
        try:
            min_value = np.abs(float(self.text_low.text()))
            max_value = np.abs(float(self.text_high.text()))
            actual_value = float(self.text_value.text())

            if self.isLogScale():
                min_value = np.log10(max(min_value, 1e-10))
                max_value = np.log10(max(max_value, 1e-10))
                actual_value = np.log10(max(actual_value, 1e-10))
                
            if min_value != self.old_values[0] or \
                max_value != self.old_values[2] or \
                actual_value != self.old_values[1]:
                
                self.slider.setValue(actual_value)
                self.lower_slider.setValue(min_value)
                self.upper_slider.setValue(max_value)

                self.updateInfo()

                self.old_values = (min_value, actual_value, max_value)

                # Emit a signal for other widgets
                self.sliderMoved.emit(
                    self.lowerValue(), self.centralValue(), self.upperValue())
                self.sliderReleased.emit(
                    self.lowerValue(), self.centralValue(), self.upperValue())

        except ValueError:
            pass

        self.connect_line_edits()


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)

    window = QBoundSliderWithEdit("Test variable:")
    window.setPrecision(5)
    window.setScale("log")
    window.setRange(0.0001, 1.5)
    window.setUncertaintyRange(2, 2)
    window.setValue((0.083, 0.083, 0.114))

    # # Test dB scale with scale=linear
    # window = QBoundSliderWithEdit("Test variable:")
    # window.setPrecision(7)
    # window.setRange(-300, -100)
    # window.setUncertaintyRange(-100, -100)
    # window.setValue((-200, -196, -192))


    window.show()
    sys.exit(app.exec_())
