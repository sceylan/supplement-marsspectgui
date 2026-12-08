# #!/usr/bin/env python3
# -*- coding: utf-8 -*-
""" 
Utility tool that reads in the inventory, selects all channels, 
and creates a new inventory with single epoch per channel.
"""
import os
import sys
import obspy

def channel_exists(inv, network, station, channel):
    """ Check if a channel exists in the given inventory"""
    for net in inv:
        if net.code == network:
            for sta in net:
                if sta.code == station:
                    for cha in sta:
                        if cha.code == channel:
                            return True
    return False

def consolidate_channel_epochs(inventory):
    # Placeholder for the new inventory structure
    new_inventory = obspy.Inventory(networks=[], source=inventory.source)
    
    for network in inventory:
        new_network = network.copy()
        new_network.stations = []
        for station in network:
            new_station = station.copy()
            new_station.channels = []
            channel_dict = {}
            for channel in station:
                # Create a unique identifier for the channel considering location code
                channel_id = f"{channel.code}.{channel.location_code}"
                if channel_id not in channel_dict:
                    channel_dict[channel_id] = [channel]
                else:
                    channel_dict[channel_id].append(channel)
            for channels in channel_dict.values():
                if len(channels) > 1:
                    # Consolidate epochs
                    start_dates = [ch.start_date for ch in channels if ch.start_date]
                    end_dates = [ch.end_date for ch in channels if ch.end_date]
                    unified_start_date = min(start_dates) if start_dates else None
                    unified_end_date = max(end_dates) if end_dates else None
                    
                    # Copy metadata from the first channel (assuming they are identical)
                    new_channel = channels[0].copy()
                    new_channel.start_date = unified_start_date
                    new_channel.end_date = unified_end_date
                    new_station.channels.append(new_channel)
                else:
                    new_station.channels.extend(channels)
            new_network.stations.append(new_station)
        new_inventory.networks.append(new_network)
    
    return new_inventory

def print_inventory(inventory):
    for network in inventory:
        print(f"Network: {network.code}")
        for station in network:
            print(f"  Station: {station.code}")
            for channel in station:
                print(f"    Channel: {network.code}.{station.code} {channel.location_code}.{channel.code}")
                print(f"      Start date: {channel.start_date}")
                print(f"      End date: {channel.end_date}")

def check_uniqeness(inventory):
    """ Check if the inventory has unique channels"""
    channel_set = set()
    for network in inventory:
        for station in network:
            for channel in station:
                channel_id = f"{network.code}.{station.code}.{channel.location_code}.{channel.code}"
                if channel_id in channel_set:
                    raise ValueError(f"Duplicate channel: {channel_id}")
                else:
                    channel_set.add(channel_id)

def check_response(inv):
    """ Check if the inventory has response information"""
    for network in inv:
        for station in network:
            for channel in station:
                if channel.response is None:
                    raise ValueError(f"Missing response for {network.code}.{station.code}.{channel.location_code}.{channel.code}")

def main():
    # Paths
    inventory_file = os.path.join('..', 'data', 'inventory_ELYSE.xml')
    if not os.path.exists(inventory_file):
        print("The inventory file does not exist. Exiting.")
        sys.exit(1)

    output_file = os.path.join('..', 'data', 'inventory_single_epoch_ELYSE.xml')

    # Read in the inventory
    inv = obspy.read_inventory(inventory_file)
    
    consolidated_inventory = consolidate_channel_epochs(inv)
    check_uniqeness(consolidated_inventory)
    check_response(consolidated_inventory)
    # print_inventory(consolidated_inventory)

    # Write the new inventory
    consolidated_inventory.write(output_file, 'stationxml')

if __name__ == "__main__":
    main()

