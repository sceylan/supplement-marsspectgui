# *-* coding: utf-8 *-*
"""
Module to add an omega exponent to the spectral fitting output file.
This exponent has been added to the fitting analysis after the initial
fitting exercise. It needs to added to each event at the event level.
"""
import json

def add_omega_exponent():
    # Read the spectral fitting output file
    with open("../spectral-fitting-parameters.json", "r") as f:
        spectral_fitting_output = json.load(f)

    # Add the omega exponent to the fitting analysis. The default
    # value used in the initial fitting is 2.0.
    for event in spectral_fitting_output:
        event_dict = spectral_fitting_output[event]
        event_dict["omega"] = 2.0
        print(f"Added omega exponent to {event}")
        
    # Write the updated spectral fitting output file
    with open("../spectral-fitting-parameters.json", "w") as f:
        json.dump(spectral_fitting_output, f, indent=4)

if __name__ == "__main__":
    add_omega_exponent()
