# -*- coding: utf-8 -*-
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem

class CheckBoxTreeItem(QTreeWidgetItem):
    """
    Checkbox tree item for the CheckBoxTree widget.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFlags(self.flags() | Qt.ItemIsUserCheckable)
        self.setCheckState(0, Qt.Checked)
        self.setChildIndicatorPolicy(QTreeWidgetItem.DontShowIndicatorWhenChildless)

class CheckBoxTree(QTreeWidget):
    """ 
    QTreeWidget sublass that allows for checkboxes. The children 
    items are checked or unchecked when the parent state states and
    vice versa.
    """
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setColumnCount(1)
        self.setHeaderHidden(True)
        self.setRootIsDecorated(True)
        self.setAlternatingRowColors(True)
        self.setAnimated(True)
        self.setSortingEnabled(True)
        self.setExpandsOnDoubleClick(True)
        self.setDragEnabled(False)
        self.setDragDropMode(QTreeWidget.NoDragDrop)
        self.setSelectionMode(QTreeWidget.SingleSelection)
        self.setMouseTracking(True)
        
        self.itemChanged.connect(self.handleItemChanged)

    def handleItemChanged(self, item, column):
        if item.checkState(column) == Qt.Checked:
            self.checkChildren(item)
            self.checkParent(item)
        elif item.checkState(column) == Qt.Unchecked:
            self.uncheckChildren(item)
            self.checkParent(item)

    def checkChildren(self, item):
        for i in range(item.childCount()):
            child = item.child(i)
            if not child.isDisabled():
                child.setCheckState(0, Qt.Checked)
                self.checkChildren(child)

    def uncheckChildren(self, item):
        for i in range(item.childCount()):
            child = item.child(i)
            if not child.isDisabled():
                child.setCheckState(0, Qt.Unchecked)
                self.uncheckChildren(child)

    def checkParent(self, item):
        parent = item.parent()
        if parent is not None:
            allChecked = True
            for i in range(parent.childCount()):
                child = parent.child(i)
                if not child.isDisabled() and child.checkState(0) != Qt.Checked:
                    allChecked = False
                    break
            parent.setCheckState(0, Qt.Checked if allChecked else Qt.PartiallyChecked)
            self.checkParent(parent)
