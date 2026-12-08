#!/usr/bin/env python3
# -*- coding: utf-8 -*-
""" 
Reads the results from the spectral fitting 
and completes the missing time windows
"""

import os
import json
import sys
one_dir_up = os.path.join(".", "..")
sys.path.insert(0, one_dir_up)
from core.mqs_reports.catalog import Catalog


def get_config():
    path = os.path.abspath(__file__)
    dir_path = os.path.dirname(path)

    with open(os.path.join(dir_path, '..', 'gui', 'config.json'), 'r+') as config_file:
        config = json.load(config_file)

        return config
    
def read_catalog(path_to_quakeml, 
                 quality=('A', 'B', 'C'),
                 type_select="noSF"):
    """ Read the catalog from the given path. """
    print("Reading the catalog for overlap GUI")
        
    catalog = Catalog(
            fnam_quakeml=path_to_quakeml, quality=quality, 
            type_select=type_select)

    return catalog

def get_event_from_catalog(catalog, event_name):
    """ Get the event from the catalog with the given event id. """
    for event in catalog:
        if event.name == event_name:
            return event

if __name__ == "__main__":  
    # Start of the script
    config = get_config()
    file_to_merge = config['fitting-output-file']
    catalog = read_catalog(config['catalog'])


    tags = ["noise_start", "noise_end", "P_spectral_start", "P_spectral_end",
            "S_spectral_start", "S_spectral_end"]

    with open(file_to_merge, 'r') as f:
        fitting_output = json.load(f)

        for event_name, event_fitting_output in fitting_output.items():
            event_itself = get_event_from_catalog(catalog, event_name)
            if event_itself is None:
                print("Event {} not found in the catalog".format(event_name))
                raise ValueError

            for tag in tags:
                if tag not in event_fitting_output or event_fitting_output[tag] is None:
                    print("Event {} is missing `{}`".format(event_name, tag))

                    missing_value = event_itself.picks[tag]
                    print("\tSetting {} to {}".format(tag, missing_value))

                    event_fitting_output[tag] = missing_value
                    print("\tNew value: {}".format(event_fitting_output[tag]))

    with open("corrected_fitting_file.json", 'w') as f:
        json.dump(fitting_output, f, indent=4)

    print("Done")
    print("The new file is saved as `corrected_fitting_file.json`")
    print("Check the {} and replace the old one with it".format(file_to_merge))
    print("You can use the following command to check:")
    print("\t$ vim -d corrected_fitting_file.json {}".format(file_to_merge))

