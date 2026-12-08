# -*- coding: utf-8 -*-
"""
Task handler class for the spectral control widget.
"""
import os
import shutil
import json
from datetime import datetime
import obspy
import logging
from ..base import Handler

class HandlerSpectraControlPanel(Handler):
    def __init__(self, fitter, view):
        super().__init__(fitter, view)

    def snapshot(self, config):
        # Get the directory the output file is. The history snapshot
        # will be saved under the same path.
        config_file_dir = os.path.dirname(
            os.path.abspath(config['fitting-output-file']))
        
        # Check if the history folder exists, if not create one
        history_dir = os.path.join(config_file_dir, '.fittinghistory') 
        if not os.path.exists(history_dir):
            os.mkdir(history_dir)
            logging.getLogger().info("[{}] '.fittinghistory' is created. " 
                                     "Fitting history will be stored here".format(
                                         self.__class__.__name__))
            
        try:
            # Take a copy of the current file. The back-up filename
            # is the current timestamp.
            source = config['fitting-output-file']
            target = os.path.join(history_dir, datetime.now().strftime(
                "%Y%m%d-%H%M%S") + '.json')
                
            shutil.copyfile(source, target)

            logging.getLogger().info("[{}] Fitting snapshot taken".format(
                        self.__class__.__name__))
        except:
            logging.getLogger().error(
                "[{}] Exception while taking fitting snapshot".format(
                    self.__class__.__name__))
                
    def save_fitting_parameters(self, config, parameters):
        """" 
        Method to handle the save command from the SpectralControlPanel.
        The method manages all necessary actions including creating the
        history folder, taking backups, and updating the current file.
        """
        # If the output file does not exist, create a new one.
        if not os.path.exists(config['fitting-output-file']):
            with open(config['fitting-output-file'], 'r+', encoding='utf-8') as fitting_file:
                empty_dict = dict()
                json.dump(empty_dict, fitting_file, ensure_ascii=True, indent=4)

        # Open the output file in read/write mode
        with open(config['fitting-output-file'], 'r+', encoding='utf-8') as fitting_file:
            try:
                content = json.load(fitting_file)

                # Set the last modified date for the event 
                modified_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                parameters.round_parameters()
                parameters.set_value(
                    None, parameters.LAST_MODIFIED, modified_at)
                
                # Replace/add the updated content
                content[parameters.event_name] = \
                    parameters.to_json(include_name=False)
                
                # We are in read/write mode. To replace the file content,
                # go to the first pointer and remove all the content from 
                # the memory by file.truncate()
                fitting_file.seek(0)
                fitting_file.truncate()
                
                # Now dump the new modified content
                json.dump(content, fitting_file, ensure_ascii=True, indent=4)

            except json.decoder.JSONDecodeError:
                # Empty file
                logging.getLogger().warning(
                    "[{}] Empty output file. Dumping the first event".format(
                        self.__class__.__name__))
                json.dump(parameters.to_json(include_name=True), fitting_file, 
                          ensure_ascii=True, indent=4)

        # Take a copy of the current state
        self.snapshot(config)

        # Write another file only for the event under the events directory.
        # This file always includes the latest settings.
        with open(os.path.join(
            'events', parameters.event_name, 
            parameters.event_name + '.json'), 'w+') as eventfile:
            
            json.dump(parameters.to_json(include_name=True), eventfile, 
                          ensure_ascii=True, indent=4)
        
    def load_parameters_from_file(self, config, parameters):
        """ Load the fitting parameters from the output file. """
        # Event name must be set in the parameters before calling 
        # this method.
        if parameters.event_name is None:
            logging.getLogger().critical(
                "[{}] No event name is set." 
                "Cannot load parameters from file.".format(
                    self.__class__.__name__))
            return
        
        with open(config['fitting-output-file'], 'r', encoding='utf-8') as fitting_file:
            try:
                # Get the parameter set from the file
                content = json.load(fitting_file)
                
                if parameters.event_name in content:
                    event = content[parameters.event_name]
                    
                    # Make sure all None entries are filled either by the defaults
                    # or from the catalog. The original input file does not have all 
                    # the key/value pairs which are used by the GUI.
                    if self.fitter is None:
                        self.fitter = self.view.getFitter()

                    # Check the spectral time windows
                    for window in ['noise_start', 'noise_end', 'P_spectral_start',
                                   'P_spectral_end', 'S_spectral_start', 
                                   'S_spectral_end']:
                        if event[window] is None:
                            event[window] = self.fitter.get_pick(window)
                    
                    # Make sure frequency ranges exist
                    defaults = self.view.get_defaults_for_event(
                        self.fitter.get_event_type())
                    
                    # Double-check the omega exponent value in the defaults
                    if 'omega' not in defaults:
                        defaults['omega'] = 2.0

                    # Double-check the slope value in the defaults
                    if 'slope' not in defaults:
                        defaults['slope'] = 0.0
                        
                    for key in ['fminP', 'fmaxP', 'fminS', 'fmaxS']:
                        for comp in ['Z', 'N', 'E']:
                            if event[comp][key] is None:
                                event[comp][key] = defaults[comp][key]
                    
                    # Check the variable ranges
                    for key in ['tstar', 'tstar-low', 'tstar-high', 
                                'A0', 'A0-low', 'A0-high', 
                                'cornerfrequency', 'cornerfreq-low', 'cornerfreq-high',
                                'StoPratio', 'StoP-low', 'StoP-high', 
                                'slope', 'omega']:
                        if event[key] is None:
                            event[key] = defaults[key]

                    parameters.set_parameters(event)
                else:
                    defaults = self.view.get_defaults_for_event(
                        self.fitter.get_event_type())
                    
                    parameters.set_parameters(defaults)

            except json.decoder.JSONDecodeError:
                # Empty file
                logging.getLogger().warning(
                    "[{}] Empty output file ".format(self.__class__.__name__))
    