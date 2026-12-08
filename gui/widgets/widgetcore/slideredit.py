# -*- coding: utf-8 -*-
"""
Widget with a QSlider and QLineEdit. Inspired by the many
examples on the internet.

Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import QWidget, QSlider, QLineEdit, QHBoxLayout
from PyQt5 import QtCore
from PyQt5.QtCore import Qt


class QSliderWithEdit(QWidget):
    sliderMoved = QtCore.pyqtSignal(float)
    sliderReleased = QtCore.pyqtSignal(float)

    def __init__(self):
        super().__init__()

        self.multiplier = 100.

        # Create a slider
        self.slider = QSlider()
        self.slider.setOrientation(1)  # Horizontal orientation
        self.slider.setMinimum(int(0.05*self.multiplier))
        self.slider.setMaximum(int(100*self.multiplier))
        self.slider.valueChanged.connect(self.update_text)
        self.slider.sliderReleased.connect(self.handle_slider_released)
        
        # Create a text box
        self.text_box = QLineEdit()
        self.text_box.editingFinished.connect(self.update_slider)
        self.text_box.returnPressed.connect(self.handle_slider_released)

        # Set initial values
        self.slider.setValue(int(0.05*self.multiplier))
        self.text_box.setText("0.05")

        # Set up layout
        layout = QHBoxLayout()
        layout.addWidget(self.slider)
        layout.addWidget(self.text_box)
        self.setLayout(layout)

        # No margins
        layout.setContentsMargins(0, 0, 0, 0)

        # Set the stretch factor to make the slider larger
        layout.setStretchFactor(self.slider, 2)
        layout.setStretchFactor(self.text_box, 1)

    def handle_slider_released(self):
        try:
            slider_value = float(self.text_box.text())
            self.slider.setValue(int(slider_value * self.multiplier))
            self.sliderReleased.emit(self.slider.value() / self.multiplier)
        except ValueError:
            pass

    def set_multiplier(self, value):
        self.multiplier = value

    def update_text(self):
        # Update the text box when the slider value changes
        value = float(self.slider.value()) / self.multiplier
        value = str(round(value, 4))
        self.text_box.setText(value)
        self.sliderMoved.emit(self.slider.value() / self.multiplier)

    def update_slider(self):
        # Update slider when text box changes
        try:
            slider_value = float(self.text_box.text())
            self.slider.setValue(int(slider_value * self.multiplier))

            # Emit a signal for other widgets
            self.sliderMoved.emit(self.slider.value() / self.multiplier)
        except ValueError:
            # Handle invalid non-numeric input
            pass

    def value(self):
        return self.slider.value() / self.multiplier
    
    @QtCore.pyqtSlot(float)
    def setMinimum(self, minval):
        self.slider.setMinimum(int(minval * self.multiplier))

    @QtCore.pyqtSlot(float)
    def setMaximum(self, maxval):
        self.slider.setMaximum(int(maxval * self.multiplier))

    @QtCore.pyqtSlot(float, float)
    def setRange(self, minval, maxval):
        self.slider.setRange(int(minval * self.multiplier), 
                             int(maxval * self.multiplier))

    @QtCore.pyqtSlot(float)
    def setValue(self, value):
        self.slider.setValue(int(value * self.multiplier))

# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     window = QSliderWithEdit()
#     window.show()
#     sys.exit(app.exec_())