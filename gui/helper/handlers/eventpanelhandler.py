# -*- coding: utf-8 -*-
from PyQt5 import QtGui, QtCore
from ..base import Handler

class HandlerEventControlPanel(Handler):
    """ 
    Handler class for the EventControlPanel class.

    Every handler has a model (data manager) and a view (gui component).
    The model in most cases are the spectral fitter itself. The view
    for this class is the EventControlPanel instance from the main GUI.
    """
    def __init__(self, fitter, view):
        super().__init__(fitter, view)

    def button_query_catalog(self):
        """
        Method to clear and refill the event name combo box with
        the given event type and quality options. The main purpose 
        of this functionality is to have a more managable combobox. 
        By default, the combo box includes all events in the catalog. 
        """
        # QComboBox instances that store the type and quality choises
        type_widgets = self.view.events_to_list['type']
        quality_widgets = self.view.events_to_list['quality']

        # Collect which types have been checked
        asked_for_types = []
        for w in type_widgets:
            if type_widgets[w].isChecked():
                _type = type_widgets[w].text()
                asked_for_types.append(str(_type))
        
        # Collect which qualities are checked 
        asked_for_quality = []
        for w in quality_widgets:
            if quality_widgets[w].isChecked():
                q = quality_widgets[w].text()
                asked_for_quality.append(q)
        
        # Query the catalog. By default, the catalog includes
        # all events (no SF) and quality A, B and C
        new_list = []
        for event in self.fitter.get_catalog():
            _type = event.mars_event_type_short
            _quality = 'Q' + event.quality
            
            if _type in asked_for_types and _quality in asked_for_quality:
                new_list.append(self.fitter.get_long_name(event))

        # If there are any events in the list...
        if len(new_list) > 0:
            # First disconnect all signals to avoid concurent update
            # triggers from the widgets
            self.view.disconnectAllSignals()

            # Clear the event list combo box
            self.view.event_name.clear()

            # Add new list of events
            # for _name in new_list:
            #     self.view.event_name.addItem(_name, userData=_name[0:6])

            # Fill the event names in the combobox instance. The text
            # includes quality and event type as well, while itemData
            # will be only the event name. 
            # The color of the text will be red if the event is not saved
            # before, blue if it is saved but not fitted, and black if
            # it is saved and fitted.
            _file_content = self.view._load_saved_state()
            
            for _name in new_list:
                self.view.event_name.addItem(_name, userData=_name[0:6])

                if _file_content: 
                    # This event is not saved before. Mark it with red 
                    if _name[0:6] not in _file_content:
                        self.view.event_name.setItemData(
                            self.view.event_name.count()-1, 
                            QtGui.QColor(200, 0, 0), 
                            QtCore.Qt.TextColorRole)
                    
                    elif _file_content[_name[0:6]]['last modified'] == None or \
                        _file_content[_name[0:6]]['last modified'] == '':
                        self.view.event_name.setItemData(
                            self.view.event_name.count()-1, 
                            QtGui.QColor(0, 0, 200), 
                            QtCore.Qt.TextColorRole)

            # Connect signals again
            self.view.connectAllSignals()

            # Trigger update since the event index has changed.
            # The receivers of the update will decide what to do
            # internally, if necessary.
            self.view.update_options()

        

