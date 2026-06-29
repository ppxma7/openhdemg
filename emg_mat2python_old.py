import scipy.io as sio
import pandas as pd
import numpy as np
import openhdemg.library as emg

mat = sio.loadmat(r'C:\Users\masgh\data\dataforDEMUSE\CANAPI_14TD_TA_L_RAMP_50_REALIGNED_m.mat', simplify_cells=True)
signal = mat['signal']

fsamp = float(signal['fsamp'])
raw = signal['data']          # 128 x 52625
target = signal['target']     # 1 x 52625

raw_signal = pd.DataFrame(raw.T)  # 52625 x 128
raw_signal.columns = range(raw_signal.shape[1])

ref_signal = pd.DataFrame(target.flatten(), columns=[0])

emg_length = raw_signal.shape[0]

emgfile = {
    "SOURCE": "CUSTOM",
    "FILENAME": "CANAPI_14TD_TA_L_RAMP_50",
    "RAW_SIGNAL": raw_signal,
    "REF_SIGNAL": ref_signal,
    "FSAMP": fsamp,
    "IED": 8.0,
    "EMG_LENGTH": emg_length,
    "EXTRAS": pd.DataFrame(columns=[]),
}

emgfile = emg.standardise_emgfile_dtypes(emgfile)

emg.save_openhdemg_module(
    emgfile=emgfile,
    path=r"C:\Users\masgh\data\openhdemg_modules",
    module_name="CANAPI_14TD_TA_L_RAMP_50_raw",
    compresslevel=1,
    add_checksum=True,
)

print(f"Saved: {emg_length} samples, {fsamp} Hz")