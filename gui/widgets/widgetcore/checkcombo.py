# -*- coding: utf-8 -*-
"""
Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import QComboBox
from PyQt5 import QtCore, QtGui


class QCheckableComboBox(QComboBox):
    """
    A combobox widget that contains checkbox.
    """
    def __init__(self):
        super(QCheckableComboBox, self).__init__()

        self.view().pressed.connect(self.handleItemPressed)
        self.setModel(QtGui.QStandardItemModel(self))


    def handleItemPressed(self, index):
        item = self.model().itemFromIndex(index)

        if item.checkState() == QtCore.Qt.Checked:
            item.setCheckState(QtCore.Qt.Unchecked)
        else:
            item.setCheckState(QtCore.Qt.Checked)
