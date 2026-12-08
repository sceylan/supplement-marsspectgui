# -*- coding: utf-8 -*-
"""
Widget that includes a QSlider with two handles and QLineEdit objects. 

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import QWidget, QLineEdit, QHBoxLayout
from PyQt5 import QtCore
from PyQt5.QtCore import Qt
try:
    from .sliders import QDoubleRangeSlider
except:
    from sliders import QDoubleRangeSlider

class QRangeSliderWithEdit(QWidget):
    sliderMoved = QtCore.pyqtSignal(float, float)
    sliderReleased = QtCore.pyqtSignal(float, float)

    def __init__(self):
        super().__init__()

        # Create a vertical layout
        layout = QHBoxLayout()

        self.precision = 3

        # Create a slider with two handles
        self.slider = QDoubleRangeSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0.05, 15)
        self.slider.setValue((0.1, 0.8))
        
        self.slider.sliderMoved.connect(self.update_text)
        self.slider.sliderReleased.connect(self.handle_slider_released)

        # Create two line edit widgets for lower and upper values
        self.text_low = QLineEdit()
        self.text_high = QLineEdit()
        self.text_low.editingFinished.connect(self.update_slider)
        self.text_high.editingFinished.connect(self.update_slider)
        self.text_low.returnPressed.connect(self.handle_slider_released)
        self.text_high.returnPressed.connect(self.handle_slider_released)

        self.update_text()

        # Add the slider to the layout
        layout.addWidget(self.slider, stretch=2)
        
        # Layout for the two line edits
        layout_edits = QHBoxLayout()
        layout_edits.addWidget(self.text_low)
        layout_edits.addWidget(self.text_high)
        layout.addLayout(layout_edits, stretch=1)

        # No margins
        layout.setContentsMargins(0, 0, 0, 0)
        layout_edits.setContentsMargins(0, 0, 0, 0)

        # Set layout for the main widget
        self.setLayout(layout)

    def value(self):
        min_value = self.slider.low()
        max_value = self.slider.high()
        return (min_value, max_value)
    
    def handle_slider_released(self):
        self.sliderReleased.emit(self.slider.low(), self.slider.high())
        
    def setRange(self, minvalue, maxvalue):
        self.slider.setRange(minvalue, maxvalue)
        
    @QtCore.pyqtSlot(float, float)
    def setValue(self, minval, maxval):
        self.slider.setValue((minval, maxval))
        self.update_text()
        
        # # Emit a signal for other widgets
        # self.sliderMoved.emit(self.slider.low() / self.multiplier, 
        #                       self.slider.high() / self.multiplier)

        
    def format_float(self, number):
        return "{:.{}f}".format(number, self.precision)
    
    def update_text(self):
        # Update line edits when slider changes
        self.text_low.setText("{}".format(
            self.format_float(self.slider.low())))
        
        self.text_high.setText("{}".format(
            self.format_float(self.slider.high())))

    def update_slider(self):
        # Update slider when text box changes
        try:
            min_value = float(self.text_low.text())
            max_value = float(self.text_high.text())
            
            self.slider.setValue((min_value, max_value))

            # Emit a signal for other widgets
            self.sliderMoved.emit(self.slider.low(),  self.slider.high())
        
        except ValueError:
            # Handle invalid input (non-numeric)
            pass


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    window = QRangeSliderWithEdit()
    window.show()
    sys.exit(app.exec_())
