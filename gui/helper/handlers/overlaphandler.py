# -*- coding: utf-8 -*-
"""
Task handlers for spectral overlaps.
"""
import os
import shutil
import json
from datetime import datetime
import logging
import obspy
import numpy as np
from ..base import Handler
from core.mqs_reports.catalog import Catalog
from obspy.signal.util import next_pow_2
from matplotlib import mlab as mlab


def calc_PSD(tr, winlen_sec, overlap, detick_nfsamp=0, padding=True):
    Fs = tr.stats.sampling_rate

    winlen = min(winlen_sec * Fs,
                 (tr.stats.endtime - tr.stats.starttime) * Fs / 2.)
    NFFT = next_pow_2(winlen)
    noverlap = np.floor(NFFT * overlap) # noverlap=NFFT // 2

    if padding:
        pad_to = np.max((NFFT * 2, 1024))
    else:
        pad_to = NFFT
    p, f = mlab.psd(tr.data,
                    Fs=Fs, NFFT=int(NFFT), detrend='linear',
                    pad_to=int(pad_to), noverlap=int(noverlap))
    return f, p



class CatalogHandler(object):
    def __init__(self, overlap_control_panel=None):
        self.overlap_control_panel = overlap_control_panel
        self.catalog = None

    def getCatalog(self):
        return self.catalog
    
    def setOverlapControlPanel(self, overlap_control_panel):
        self.overlap_control_panel = overlap_control_panel

    def getOverlapControlPanel(self):
        return self.overlap_control_panel
    
    def read_catalog(self, path_to_quakeml, 
                     quality=('A', 'B', 'C'),
                     type_select="noSF"):
        """ Read the catalog from the given path. """
        logging.getLogger().info(
            "[{}] Reading the catalog for overlap GUI".format(
                self.__class__.__name__))
        
        self.catalog = Catalog(
            fnam_quakeml=path_to_quakeml, quality=quality, 
            type_select=type_select)

        return self.catalog
    
    def read_waveforms(self, waveform_path):
        """ Read the waveform file and return the ObsPy stream."""
        try:
            return obspy.read(waveform_path)
        except Exception as e:
            logging.getLogger().error(
                "[{}] Error while reading the waveform file: {}".format(
                    self.__class__.__name__, e))
            return None
        
    def get_events(self):
        """ Return the events in the catalog. """
        return [event for event in self.catalog]
    
    def get_event_type(self, event):
        return event.mars_event_type_short
    
    def get_event_distance(self, event):
        return event.distance
    
    def get_event_quality(self, event):
        """ Combines the quality with `Q` and returns it """
        return "Q" + event.quality
    
    def get_event_name(self, event):
        """ Returns the official even name """
        return event.name
    
    def get_long_name(self, event):
        """ 
        Returns the event name and qualities mainly to be used 
        by widgets as event label with additonal identifiers, 
        e.g. S0235b [BB, QA]
        """
        return "{} [{}, {}]".format(
            self.get_event_name(event), 
            self.get_event_type(event), 
            self.get_event_quality(event))

    def group_events_by(self, group_by, events_dict):
        """ Group the events by the given option. """
        if group_by == 'type':
            return self.group_events_by_type(events_dict)
        elif group_by == 'quality':
            return self.group_events_by_quality(events_dict)
        elif group_by == 'quality_type':
            return self.group_events_by_quality_type(events_dict)
        elif group_by == 'type_quality':
            return self.group_events_by_type_quality(events_dict)
        elif group_by == 'distance':
            return self.group_events_by_distance(events_dict)
    
    def group_events_by_distance(self, events_dict):
        """ Group the events by distance and then type then quality. """
        distance_bins = [0, 20, 35, 50, 80, 180]
        
        # Create a dictionary for the distance bins
        grouped_events = {}

        for event_name in events_dict:
            event = events_dict[event_name]['event']

            distance = self.get_event_distance(event)
            if distance is None:
                distance = 0

            # Assign the event to the correct distance bin, then type, then quality
            for i in range(len(distance_bins)-1):
                if distance >= distance_bins[i] and distance < distance_bins[i+1]:
                    _bin_str = "{}-{}".format(distance_bins[i], distance_bins[i+1])
                    
                    if _bin_str not in grouped_events:
                        grouped_events[_bin_str] = {}
                    
                    event_type = self.get_event_type(event)
                    if event_type not in grouped_events[_bin_str]:
                        grouped_events[_bin_str][event_type] = {}
                    
                    quality = self.get_event_quality(event)
                    if quality not in grouped_events[_bin_str][event_type]:
                        grouped_events[_bin_str][event_type][quality] = []
                    
                    grouped_events[_bin_str][event_type][quality].append(events_dict[event_name])
                    break
            
                



        # for event_name in events_dict:
        #     event = events_dict[event_name]['event']

        #     distance = self.get_event_distance(event)
        #     if distance is None:
        #         distance = 0

        #     # Assign the event to the correct distance bin
        #     for i in range(len(distance_bins)-1):
        #         if distance >= distance_bins[i] and distance < distance_bins[i+1]:
        #             _bin_str = "{}-{}".format(distance_bins[i], distance_bins[i+1])
                    
        #             if _bin_str not in grouped_events:
        #                 grouped_events[_bin_str] = []
                    
        #             grouped_events[_bin_str].append(events_dict[event_name])
        #             break

        return grouped_events
    
    def group_events_by_type_quality(self, events_dict):
        """ Group the events by type. """
        grouped_events = {}
        
        for event_name in events_dict:
            event = events_dict[event_name]['event']

            quality = self.get_event_quality(event)
            event_type = self.get_event_type(event)
            if event_type not in grouped_events:
                grouped_events[event_type] = {}
            if quality not in grouped_events[event_type]:
                grouped_events[event_type][quality] = []

            grouped_events[event_type][quality].append(events_dict[event_name])
        
        return grouped_events
        
    def group_events_by_quality_type(self, events_dict):
        """ Group the events by type. """
        grouped_events = {}
        
        for event_name in events_dict:
            event = events_dict[event_name]['event']

            quality = self.get_event_quality(event)
            event_type = self.get_event_type(event)
            if quality not in grouped_events:
                grouped_events[quality] = {}
            if event_type not in grouped_events[quality]:
                grouped_events[quality][event_type] = []
                
            grouped_events[quality][event_type].append(events_dict[event_name])
        
        return grouped_events
    
    def group_events_by_type(self, events_dict):
        """ Group the events by type. """
        grouped_events = {}
        
        for event_name in events_dict:
            event = events_dict[event_name]['event']

            event_type = self.get_event_type(event)
            if event_type not in grouped_events:
                grouped_events[event_type] = []
            grouped_events[event_type].append(events_dict[event_name])
        
        return grouped_events
    
    def group_events_by_quality(self, events_dict):
        """ Group the events by type. """
        grouped_events = {}
        
        for event_name in events_dict:
            event = events_dict[event_name]['event']

            quality = self.get_event_quality(event)
            if quality not in grouped_events:
                grouped_events[quality] = []
            grouped_events[quality].append(events_dict[event_name])
        
        return grouped_events
    
    
    def calculate_M0(self, fc, shear_modulus=3.0e10):
        """ Calculate the moment magnitude from the corner frequency. """
        return shear_modulus * (2*np.pi*fc)**2
    
    def calculate_spectra(self, stream, event_info, winlen_sec, overlap=0.5,
                          padding=True, detick_nfsamp=0):
        """ Calculate the spectra for the given stream. """
        logging.getLogger().info(
            "[{}] Calculating spectra: {}".format(
                self.__class__.__name__, event_info['Event info']))
        
        # ==========================================
        ##BUG when no time windows in the file.
        # ==========================================
        # get spectral windows for the event
        noise_start = obspy.UTCDateTime(event_info['noise_start'])
        noise_end = obspy.UTCDateTime(event_info['noise_end'])
        p_start = obspy.UTCDateTime(event_info['P_spectral_start'])
        p_end = obspy.UTCDateTime(event_info['P_spectral_end'])
        s_start = obspy.UTCDateTime(event_info['S_spectral_start'])
        s_end = obspy.UTCDateTime(event_info['S_spectral_end'])
        
        spectral_windows = {
            'noise': (noise_start, noise_end),
            'P': (p_start, p_end),
            'S': (s_start, s_end)}

        result = {}
        for comp in ['Z', 'N', 'E']:
            result[comp] = {}

            for window, (start, end) in spectral_windows.items():
                trace = stream.select(channel='*' + comp)[0].copy()
                trace = trace.trim(starttime=start, endtime=end)

                if trace.stats.npts > 0:
                    f, p = calc_PSD(trace, winlen_sec, overlap,
                                    detick_nfsamp=detick_nfsamp,
                                    padding=padding)
                else:
                    f, p = [], []

                result[comp][window] = (f, p)

        result['fc'] = event_info['cornerfrequency']
        result['A0'] = event_info['A0'] #self.calculate_M0(event_info['cornerfrequency'])
        result['event_info'] = event_info
        result['distance'] = event_info['distance']
        
        return result
    