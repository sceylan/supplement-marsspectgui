# marsspectgui
**Spectral fitting tool for marsquakes recorded by the InSight mission**

**Contributors directly involved in development, testing & design:** 
  - Savas Ceylan, ETH Zurich [@sceylan](https://github.com/sceylan)
  - Simon Staehler, ETH Zurich [@sstaehler](https://github.com/sstaehler)
  - Nikolaj (Niko) Dahmen, ETH Zurich [ndahmen](https://erdw.ethz.ch/personen/profil.MjQ0MDQ2.TGlzdC83NzMsOTI0MjA1OTI2.html)
  - Geraldine Zenhausern, ETH Zurich [@gzenhaeusern](https://github.com/gzenhaeusern)
  - John Clinton, Swiss Seismological Service, ETH Zurich [jclinton](http://www.seismo.ethz.ch/en/about-us/all-employees/john-francis-clinton/)

**Highlights:** 
 
 - ```marsspectgui``` is developed to do advanced spectral fitting using the marsquake recordings from InSight. 
     - The fitting methods are developed by S. Staehler to account for variation on both high- and low-frequency parts of the spectra (~above and below 1 Hz, respectively) as well as the shape and amplification of the 2.4 Hz resonance (a common feature observed at InSight's landing site). S. Ceylan developed the GUI and integrated a modified and tailored version of the original codes for GUI functionality. This tool can use original downlinked InSight data, as well as the deglitched and denoised waveforms from Paul Davis and Nikolaj Dahmen. 

    - The second focus of the tool includes spectra overlapping. The codes are developed to enable users to compute, normalize and plot the spectra of the event processed within the GUI on top of each other. 

## Installation and launch

On macOS or Linux, use Python 3 with `venv` and `pip` in a graphical desktop session. From the repository root, the directory containing `start.py`, run:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install PyQt5 pyqtgraph numpy scipy obspy matplotlib lxml tqdm
python start.py
```

To launch again, return to the repository root, activate `.venv`, and run `python start.py`. The app resolves data paths relative to this directory.

The bundled waveform cache covers the startup event `S1415a`. Fitting an event with missing waveforms or a cached origin that differs from the configured catalog requires a SeisComP Data Structure (SDS) waveform archive. If you have one, set `sds-path` in `gui/config.json` to its location. Use a writable copy of the repository because saving a fit updates `spectral-fitting-parameters.json` and the corresponding per-event JSON under `events/`.

## Folder layout

- `gui/` contains the application windows, controls, plots, and configuration.
- `core/` contains the spectral fitting code and Marsquake Service catalog and waveform utilities.
- `data/` contains the event catalog, instrument inventories, H/V correction tables, and initial fitting inputs.
- `events/` contains the bundled waveforms and saved fits for individual events.
- `bin/` contains standalone scripts for preparing inputs and checking H/V curves.
