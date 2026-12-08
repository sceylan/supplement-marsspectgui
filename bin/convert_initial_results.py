#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
This module converts the results of S. Staehler to MarsSpectGUI format.
The input file is `data/manual-fits-sstaehler.json`. The output is saved 
under the root of this package as `spectral-fitting-parameters.json`. 
The output file name might change depending on what is defined in 
config.json under ["fitting-output-file"] variable.
"""
import json
import os
import codecs
import sys
sys.path.insert(0, '../gui/datapool')
from fittingparam import FittingParameterPool

# Load the configuration
config_file_path = os.path.join('..', 'gui', 'config.json')
with open(config_file_path, 'r') as configfile:
    configuration = json.load(configfile)

# Full path to the output file in MarsSpectGUI format
output_file_path = configuration['fitting-output-file'] 
print("The output file is `{}`".format(output_file_path))

# The input file from the analysis of S. Staehler
input_file = os.path.join("..", "data", "manual-fits-sstaehler.json")
try:
    with open(input_file, "r") as in_file:
        initial_results = json.load(in_file)
except json.decoder.JSONDecodeError:
    with open(input_file, "r") as in_file:
        initial_results = json.load(codecs.open(
            input_file, 'r', 'utf-8-sig'))
print("The input file is `{}`".format(input_file))

# The map to convert dict keys as {"old-key": "new-key"}
# These are only the keys that need to renamed. The other
# information will be copied as is. 
tag_map = {
    "SP_ratio": "StoPratio", "ampfac": "amplification",
    "fw": "spectralwidth", "fmax": "fmaxP", "fmin": "fminP",
    "fmax_S": "fmaxS", "fmin_S": "fminS",
    "f_c": "cornerfrequency",
    "A0_high": "fit_A0_high", "A0_low": "fit_A0_low"
    }

dict_to_save = {}
for event_name in initial_results:
    pool = FittingParameterPool(event_name=event_name)
    
    for key, value in initial_results[event_name].items():
        # Check if the key needs to be renamed
        if key in tag_map:
            new_key = tag_map[key]
        else:
            new_key = key

        # Blacklist some keys such as type (now in the eventinfo entry)
        # and min/max frequencies (now component dependent)
        if new_key not in ['type', 'fminP', 'fmaxP', 'fminS', 'fmaxS']:
            pool.setValue(component=None, key=new_key, value=value)
    
        # Set the frequencies per component
        if new_key in ['fminP', 'fmaxP', 'fminS', 'fmaxS']:
            for _comp in ['Z', 'N', 'E']:
                pool.setValue(component=_comp, key=new_key, value=value)

    if "type" in initial_results[event_name]:
        event_info = "{} [{}]".format(
            event_name, initial_results[event_name]["type"])
        pool.setValue(component=None, key=pool.INFO, value=event_info)

    dict_to_save[event_name] = pool.to_json(include_name=False)

# Copy is done. Dump the file
with open(output_file_path, 'w+') as out_json:
    sorted_dict = dict(sorted(dict_to_save.items()))
    json.dump(sorted_dict, out_json, ensure_ascii=True, indent=4)
