class WaveformParameterPool:
    DATASET_NATIVE = 'Downlinked'
    DATASET_DENOISED = 'Denoised'
    DATASET_DEGLITCHED = 'Deglitched'

    def __init__(self):
        self.event_name = 'S1415a'
        self.dataset = WaveformParameterPool.DATASET_NATIVE
        self.filter_min_freq = 0.2
        self.filter_max_freq = 5.0
        self.filter_zero_phase = False
        self.filter_order = 4
        self.filter_apply = True
        self.use_default_windows = True
        self.use_catalog_windows = False
        self.use_manual_windows = False

    def __eq__(self, other):
        if isinstance(other, WaveformParameterPool):
            if self.event_name == other.event_name and \
                self.dataset == other.dataset and \
                self.filter_min_freq == other.filter_min_freq and \
                self.filter_max_freq == other.filter_max_freq and \
                self.filter_zero_phase == other.filter_zero_phase and \
                self.filter_order == other.filter_order and \
                self.filter_apply == other.filter_apply and \
                self.use_default_windows == other.use_default_windows and \
                self.use_manual_windows == other.use_manual_windows and \
                self.use_catalog_windows == other.use_catalog_windows:
                
                return True
        return False
    
    def __hash__(self):
        return hash(self.fitting_param)
    
    def __str__(self):
        content = "{} | Dataset: {} | Filter: {}-{}Hz, order: {}, zero-phase: {}".format(
            self.event_name, self.dataset, str(self.filter_min_freq), 
            str(self.filter_max_freq), str(self.filter_order), str(self.filter_zero_phase))
        return content
        