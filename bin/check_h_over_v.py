#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module to plot the digitized H/V curve from Carrasco et al. (2022),
with Fig6c from the paper overlain for checking. The digitization
is done on Fig5a which has a slightly broader frequency range than 
Fig6c.

Staehler used a smooth version of the curve eliminating the 2.4Hz mode.
MarsSpectGUI uses the whole curve. 

DOI: https://doi.org/10.1093/gji/ggac391
"""
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from scipy.interpolate import interp1d
import os
import numpy as np

def ratio_HV(source="gui"):
    if source not in ["gui", "digitized", "Staehler"]:
        raise ValueError("H/V curve should be one of " + 
                         str(["gui", "digitized", "Staehler"]))
    
    if source == "Staehler":
        raw_spec = np.asarray([
            [0.05 , 1.312], [0.700, 1.190], [1.183, 1.169],
            [1.869, 1.162], [2.693, 1.149], [3.500, 1.268],
            [4.549, 1.561], [5.307, 2.274], [5.973, 3.002],
            [6.519, 4.126], [7.262, 6.593], [7.684, 7.149],
            [8.386, 7.026], [9.438, 6.080], [11.068, 6.151],
            [12.781, 7.445], [15.618, 7.067], [19.682, 9.222],
            [22.267, 15.080], [23.201, 21.092], [24.175, 28.661],
            [25.713, 19.907], [26.518, 12.034], [30.000, 8.120]])
        
    elif source == "digitized":
        this_path = os.path.dirname(os.path.abspath(__file__))
        raw_spec = np.loadtxt(os.path.join(this_path, "..", "data", 
                        'Carrasco_H_over_V.csv'), delimiter=',')
        
    elif source == "gui":
        this_path = os.path.dirname(os.path.abspath(__file__))
        raw_spec = np.loadtxt(os.path.join(this_path, "..", "data", 
                        'Carrasco_H_over_V_corrected.csv'), delimiter=',')
    
    # Return raw data points and interpolated curve
    return raw_spec, interp1d(x=raw_spec[:, 0], y=raw_spec[:, 1], 
                              kind='cubic', bounds_error=False, 
                              fill_value='extrapolate')


def plot():
    fig = plt.figure(figsize=(13, 8))
    ax = fig.add_subplot()

    # Axis for plotting the image from Carrasco. After plotting
    # the image, turn the axes off so that it doesn't mask actual
    # data limits. We need this because image is a raster dataset
    # with essentially linear scale.
    ax_tw_x = ax.twinx()
    ax_tw_x.axis('off')
    ax2 = ax_tw_x.twiny()
    img = mpimg.imread('Screenshot_HV.png')
    imgplot = ax2.imshow(img, aspect='auto', origin='upper', alpha=0.85,
                         extent=(7.8, 30.6, -4.1, 30.2), clip_on=False)
    ax2.axis('off')
    ax2.set_xlim(0.05, 30)
    ax2.set_ylim(0.5, 30)

     # For comparison, what S. Staehler used with his digitized version
    staehler_spec, staehler_interp = ratio_HV(source="Staehler")
    ax.plot(staehler_spec[:,0], staehler_spec[:,1], 
            color='cyan', marker='s', ms=5, lw=0, ls=None,
            label="S.Staehler")
    ax.plot(staehler_spec[:,0], staehler_interp(staehler_spec[:,0]), 
            color='tab:cyan', lw=3, ls='--')
    
    # The actual digitized version
    digit_spec, digit_interp = ratio_HV(source="digitized")
    ax.plot(digit_spec[:,0], digit_spec[:,1], 
            color='orange', marker='o', ms=5, lw=0, ls=None,
            label="Digitized from Carrasco et al.")
    ax.plot(digit_spec[:,0], digit_interp(digit_spec[:,0]), 
            color='tab:orange', lw=2, ls=':')
    
    # H/V corrected at the lower end similar to S. Staehler. 
    # Below 0.3Hz, the digitized values are ignored and visually
    # extrapolated to 0.05Hz.
    digit_spec, digit_interp = ratio_HV(source="gui")
    ax.plot(digit_spec[:,0], digit_spec[:,1], 
            color='crimson', marker='o', ms=5, lw=0, ls=None,
            label="MarsSpectGUI")
    ax.plot(digit_spec[:,0], digit_interp(digit_spec[:,0]), 
            color='tab:red', lw=3, ls=':')
    
    ax.set_zorder(2)
    ax.set_facecolor('none')
    ax.set_xlim(0.05, 30)
    ax.set_ylim(0.5, 30)
    ax.set_xlabel('Frequency [Hz]')
    ax.set_ylabel('H/V')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.grid(axis="both", which="both", ls=":", lw=1.5)
    ax.legend()

    plt.title("Digitized H/V curves overlain on Fig.6c of\n"
              "Carrasco et al. (2022)", fontsize=10)
    plt.savefig('../data/Carrasco_digitized_HV.png', dpi=150)
    plt.show()

if __name__ == "__main__":
    plot()
