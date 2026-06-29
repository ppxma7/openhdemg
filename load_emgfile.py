import numpy as np
import pandas as pd
import openhdemg.library as emg

emgfile = emg.load_openhdemg_module(
    path=r"C:\Users\masgh\data\openhdemg_modules",
    module_name="CANAPI_BL08_TA_R_RAMP_50",
    verify_checksum=True,
)