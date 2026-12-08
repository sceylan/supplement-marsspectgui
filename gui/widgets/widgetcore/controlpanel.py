# -*- coding: utf-8 -*-
"""
Authors: Savas Ceylan, ETH Zurich
"""

from PyQt5.QtWidgets import QWidget

class ControlPanel(QWidget):
    """ Base class for all control panels """
    
    def __init__(self):
        super().__init__()
        # Parameter pool for filter widget values
        self.parameters = None

        # Parameter pool for fitting widget values
        self.fitting_pool = None

        # The listener widgets that will be updated when conditions are met.
        self.observers = []

        # The main processing instance with data, events, processing etc.
        self.fitter = None

        # Mediator class for handling signals and data
        self.handler = None

    def registerHandler(self, handler):
        self.handler = handler

    def getHandler(self):
        return self.handler 

    def disconnectAllSignals(self):
        pass

    def connectAllSignals(self):
        pass

    def initialSetup(self):
        pass

    def update_options(self):
        pass

    def registerFitter(self, fitting_manager):
        self.fitter = fitting_manager

    def getFitter(self):
        return self.fitter
    
    def notifyObservers(self):
        """ 
        Lets the observers know that they should update themselves
        with the given parameters
        """
        for observer in self.observers:
            observer.update(self.getParameters(), self.getFittingParameters(),
                            self.getFitter())

    def registerObserver(self, observer):
        """ 
        Adds a new listener object to observe the changes in control 
        parameters
        """
        self.observers.append(observer)

    def getParameters(self):
        """ Return the parameters used for filtering and data type """
        return self.parameters

    def getFittingParameters(self):
        """ Return parameters specific to fitting """
        return self.fitting_pool
    
    def registerParametersPool(self, parameters, fitting_parameters):
        """ 
        Sets the data class that stores the parameters from the 
        control panel 
        """
        self.parameters = parameters
        self.fitting_pool = fitting_parameters


