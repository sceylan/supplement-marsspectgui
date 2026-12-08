class Handler:
    def __init__(self, fitter, view):
        self.fitter = fitter
        self.view = view

    def getModel(self):
        return self.fitter
    
    def getView(self):
        return self.view
    

class BaseMediator:
    def __init__(self, fitter=None):
        # Actual computation module. Hold all the data needed
        # for various widgets
        self.fitter = fitter

    
    def registerFitter(self, fitter):
        self.fitter = fitter

   