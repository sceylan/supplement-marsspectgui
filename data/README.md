# marsspectgui
**Data directory content**
- The ```fitting-backup``` directory
  - ```spectral_fitting_SCS_17Jan2024```: The fitting performed by [@sstaehler](https://github.com/sstaehler) and [@gzenhaeusern](https://github.com/gzenhaeusern) on 17 January 2024. The folder includes the main fitting file as well as the fitting history. The results are in ```spectral-fitting-parameters.json```. The history is under ```dot_fittinghistory``` directory, which is created automatically as ```.fittinghistory``` under the project root.
  - The fitting analysis of S. Staehler [@sstaehler](https://github.com/sstaehler) in [yaml](data/fits_manual.yaml) and [json](data/manual-fits-sstaehler.json).  
  - ```spectral-fitting-parameters-DEFAULT.json```: The initial results of S.Staehler again, converted to be compatible with the GUI. These are used as the starting point for the fitting exercise.
- Inventory files for raw (downlinked), deglitched and denoised channels.
- The catalog files as QuakeML xml. Different versions can be loaded only by modifying gui/config.json file and restarting the GUI.
- $H/V$ curves:
  - ```Carrasco_H_over_V.csv```: Digitized $H/V$ curves from Carrasco et al. (2023) 
  - ```Carrasco_H_over_V_corrected.csv```: Corrected $H/V$ used in the GUI. The values below 0.3Hz are ignored from the file above similar to Staehler's practice.   
  - ```Fig5_H_over_V.jpeg``` and ```Fig6_H_over_V.jpeg```: The figures from Carrasco et al. (2023) which were used for digitizing the $H/V$.
  - [A comparison plot](data/Carrasco_digitized_HV.png) of Carrasco et al. (2023) original digitized data and what is implemented in the GUI. 

**References:**
Carrasco, Sebastián, Brigitte Knapmeyer-Endrun, Ludovic Margerin, Cédric Schmelzbach, Keisuke Onodera, Lu Pan, Philippe Lognonné, et al. “Empirical H/V Spectral Ratios at the InSight Landing Site and Implications for the Martian Subsurface Structure.” Geophysical Journal International 232, no. 2 (February 1, 2023): 1293–1310. https://doi.org/10.1093/gji/ggac391.
