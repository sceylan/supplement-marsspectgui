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
