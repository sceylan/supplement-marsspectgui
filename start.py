#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
The main executor module for the marsspectgui.

Authors: Savas Ceylan, ETH Zurich
"""
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5 import QtGui
import pyqtgraph as pg
import logging
from gui.mainwindow import MainWindow
import os 

def banner():
    """ Just for fun, prints a banner when the code starts """
    print(
        " __   __                _____                 _    _____ _    _ _____ \n"
        "|  \\/  |               / ____|               | |  / ____| |  | |_   _|\n"
        "| \\  / | __ _ _ __ ___| (___  _ __   ___  ___| |_| |  __| |  | | | |  \n"
        "| |\\/| |/ _` | '__/ __|\\___ \\| '_ \\ / _ \\/ __| __| | |_ | |  | | | |  \n"
        "| |  | | (_| | |  \\__ \\____) | |_) |  __/ (__| |_| |__| | |__| |_| |_ \n"
        "|_|  |_|\\__,_|_|  |___/_____/| .__/ \\___|\\___|\\__|\\_____|\\____/|_____|\n"
        "                             | |                                      \n"
        "                             |_|                                      \n"
        "                                         ______ _______ _    _ \n"
        "                                        |  ____|__   __| |  | |\n"
        "                                        | |__     | |  | |__| |\n"
        "                                        |  __|    | |  |  __  |\n"
        "                                        | |____   | |  | |  | |\n"
        "                                        |______|  |_|  |_|  |_| ZURICH\n"
        )                                     
                                                                       
                                                                       
class LoggingFormatter(logging.Formatter):
    """ 
    Colors logging entries by their level. The code is taken from
    https://stackoverflow.com/questions/384076/how-can-i-color-python-logging-output
    """
    grey = "\x1b[38;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    magenta = "\033[95m"
    reset = "\x1b[0m"
    format = "%(asctime)s  %(levelname)-8s  %(message)8s (%(filename)s:%(lineno)d)"
    
    FORMATS = {
        logging.DEBUG: magenta + format + reset,
        logging.INFO: grey + format + reset,
        logging.WARNING: yellow + format + reset,
        logging.ERROR: red + format + reset,
        logging.CRITICAL: bold_red + format + reset
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt, "%Y-%m-%d %H:%M:%S")
        return formatter.format(record)
    

pg.setConfigOption('background', 'white')
pg.setConfigOption('foreground', 'k')
# Make plots prettier
pg.setConfigOptions(antialias=True)

os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
sys.argv += ['--style', 'fusion']

if __name__ == "__main__":
    banner()
    app = QApplication(sys.argv)
    app.setWindowIcon(QtGui.QIcon('appicon.png'))

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    ch = logging.StreamHandler()
    ch.setFormatter(LoggingFormatter())
    logger.addHandler(ch)

    window = MainWindow()
    window.show()
    logger.info('[MarsSpectGUI] Application is ready...')
    sys.exit(app.exec_())
