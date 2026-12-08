# -*- coding: utf-8 -*-
"""
Garbage module for intermediate widget testing.

Authors: Savas Ceylan, ETH Zurich
"""
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

def check_item_visibility():
    print('check')
    for item in legend.items:
        if item[1].isVisible() != item_visibility[item[1]]:
            item_visibility[item[1]] = item[1].opts['visible']
            legend_item_changed(item[1])

def legend_item_changed(item):
    if item_visibility[item]:
        print(f"Item '{item.name()}' is now visible.")
    else:
        print(f"Item '{item.name()}' is now hidden.")

app = QApplication([])

# Create a plot with a PlotItem
plot = pg.PlotWidget()
# Add legend to the plot
legend = plot.addLegend()
curve = plot.plot([1, 2, 3, 4, 5], [2, 3, 5, 7, 11], name='Your Item Name', antialias=True)



# Dictionary to store item visibility
item_visibility = {curve: curve.isVisible()}

# Connect the slot function to the timeout signal of the timer
timer = QTimer()
timer.timeout.connect(check_item_visibility)
timer.start(1)  # Set the interval in milliseconds

# Display the plot
plot.show()

app.exec_()


# from PyQt5.QtWidgets import QApplication, QWidget, QGridLayout, QToolButton, QMenu, QCheckBox, QWidgetAction

# class MainWindow(QWidget):
#     def __init__(self):
#         super().__init__()

#         options_layout = QGridLayout()

#         self.toolbutton = QToolButton(self)
#         self.toolbutton.setText('Event types')
#         self.toolmenu = QMenu(self)

#         for i, _type in enumerate(['WB', 'BB', 'LF', 'HF', 'VF']):
#             checkbox = QCheckBox(_type, self.toolmenu)
#             checkableAction = QWidgetAction(self.toolmenu)
#             checkableAction.setDefaultWidget(checkbox)
#             self.toolmenu.addAction(checkableAction)

#         # Apply a style sheet to adjust the left margin of QCheckBox in the QMenu
#         self.toolbutton.setStyleSheet("QToolBar QMenu QCheckBox::indicator { margin-left: 50px; }")
#         self.toolmenu.setStyleSheet("QMenu QCheckBox::indicator { margin-left: 50px; margin-right:30px;}")

#         self.toolbutton.setMenu(self.toolmenu)
#         self.toolbutton.setPopupMode(QToolButton.InstantPopup)

#         options_layout.addWidget(self.toolbutton, 0, 0)
#         self.setLayout(options_layout)

# if __name__ == "__main__":
#     app = QApplication([])
#     window = MainWindow()
#     window.show()
#     app.exec_()


# from PyQt5.QtWidgets import QApplication, QComboBox, QVBoxLayout, QWidget, QPushButton

# class MyWidget(QWidget):
#     def __init__(self):
#         super().__init__()

#         # Create a QComboBox
#         self.comboBox = QComboBox()

#         # Add some items for demonstration purposes
#         self.comboBox.addItem("Item 1")
#         self.comboBox.addItem("Item 2")
#         self.comboBox.addItem("Item 3")

#         # Create a QPushButton to clear the combo box
#         clear_button = QPushButton("Clear Combo Box")
#         clear_button.clicked.connect(self.clear_combo_box)

#         # Set up the layout
#         layout = QVBoxLayout(self)
#         layout.addWidget(self.comboBox)
#         layout.addWidget(clear_button)

#     def clear_combo_box(self):
#         # Clear all items in the combo box
#         self.comboBox.clear()

# if __name__ == "__main__":
#     app = QApplication([])
#     widget = MyWidget()
#     widget.show()
#     app.exec_()

# import sys
# from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
# import pyqtgraph as pg


# class MyWidget(QWidget):
#     def __init__(self):
#         super().__init__()

#         # Create a PlotWidget
#         self.plot_widget = pg.PlotWidget()

#         # Create an ROI (Region of Interest)
#         self.roi = pg.ROI([0, 0], [2, 1], pen='r')
#         self.plot_widget.addItem(self.roi)

#         # Connect the sigRegionChangeFinished signal to a custom slot function
#         self.roi.sigRegionChangeFinished.connect(self.handle_roi_change_finished)
#         self.roi.sigRegionChanged.connect(self.handle_roi_change)

#         # Set up layout
#         layout = QVBoxLayout()
#         layout.addWidget(self.plot_widget)
#         self.setLayout(layout)

#     def handle_roi_change_finished(self):
#         print("ROI Changed:", self.roi.pos(), self.roi.size())

#     def handle_roi_change(self):
#         print("ROI is Changing:", self.roi.pos(), self.roi.size())


# class MainWindow(QMainWindow):
#     def __init__(self):
#         super().__init__()

#         # Create the main widget
#         self.central_widget = MyWidget()
#         self.setCentralWidget(self.central_widget)


# if __name__ == '__main__':
#     app = QApplication(sys.argv)
#     mainWin = MainWindow()
#     mainWin.show()
#     sys.exit(app.exec_())




# import pyqtgraph as pg
# import numpy as np

# class PlotWidgetWithShadedRegion(pg.PlotWidget):
#     def __init__(self):
#         super().__init__()

#         # Create some sample data
#         x = np.linspace(0, 10, 100)
#         y = np.sin(x)

#         # Plot the data
#         self.plot(x, y, pen='b')

#         # Create a LinearRegionItem for the shaded region
#         self.shaded_region = pg.LinearRegionItem()
#         self.addItem(self.shaded_region)

#         # Set initial range for the shaded region
#         self.shaded_region.setRegion([2, 6])

#         # Connect the sigRegionChanged signal to a custom slot
#         self.shaded_region.sigRegionChanged.connect(self.on_region_changed)

#         # Set labels for the axes
#         self.setLabel('bottom', text='X-axis')
#         self.setLabel('left', text='Y-axis')

#     def on_region_changed(self):
#         # Custom slot called when the shaded region changes
#         region = self.shaded_region.getRegion()
#         print(f"Shaded region changed: {region}")

# if __name__ == '__main__':
#     import sys
#     from PyQt5.QtWidgets import QApplication

#     app = QApplication(sys.argv)
#     widget = PlotWidgetWithShadedRegion()
#     widget.show()
#     sys.exit(app.exec_())
