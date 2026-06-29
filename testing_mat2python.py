import h5py
import numpy as np
import pandas as pd
import openhdemg.library as emg

# emgfile = emg.emg_from_samplefile()
# standard_emgfile = emg.standardise_emgfile_dtypes(emgfile)

emgfile = emg.emg_from_otb(filepath=r"C:\Users\masgh\data\dataforMUEdit\17TG_OCCLUSION_TA_PRE2_RAMP30.otb+")

