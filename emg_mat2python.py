import h5py
import numpy as np
import pandas as pd
import openhdemg.library as emg

with h5py.File(r'C:\Users\masgh\data\dataforMUEdit\CANAPI_BL08_TA_R_RAMP_50_REALIGNED.otb4_decomp.mat', 'r') as mat:
    sig = mat['signal']

    fsamp = float(sig['fsamp'][0, 0])
    raw_signal = pd.DataFrame(sig['data'][:])          # 50250 x 128
    raw_signal.columns = range(raw_signal.shape[1])

    ref_signal = pd.DataFrame(sig['target'][:], columns=[0])  # 50250 x 1

    # Pulsetrain: (2,1) of HDF5 refs -> grid 1 has data (shape 50250x6)
    pt_refs = sig['Pulsetrain'][:].flatten()
    ipts_data = mat[pt_refs[1]][:]                     # 50250 x 6
    ipts = pd.DataFrame(ipts_data)
    ipts.columns = range(ipts.shape[1])

    # Dischargetimes: (6,2) of HDF5 refs -> [mu, grid]
    dt = sig['Dischargetimes']
    mupulses = []
    for mu in range(dt.shape[0]):
        ref = dt[mu, 1]                                # grid 1
        times = mat[ref][:].flatten().astype(int)
        if times.size > 0:
            mupulses.append(times)

number_of_mus = len(mupulses)
emg_length = raw_signal.shape[0]

emgfile = {
    "SOURCE": "CUSTOM",
    "FILENAME": "CANAPI_BL08_TA_R_RAMP_50",
    "RAW_SIGNAL": raw_signal,
    "REF_SIGNAL": ref_signal,
    "IPTS": ipts,
    "MUPULSES": mupulses,
    "FSAMP": fsamp,
    "IED": 8.0,
    "EMG_LENGTH": emg_length,
    "NUMBER_OF_MUS": number_of_mus,
    "ACCURACY": pd.DataFrame(np.zeros(number_of_mus), columns=[0]),
    "EXTRAS": pd.DataFrame(),
}

emgfile["BINARY_MUS_FIRING"] = emg.create_binary_firings(
    emg_length=emg_length,
    number_of_mus=number_of_mus,
    mupulses=mupulses,
)

emgfile = emg.standardise_emgfile_dtypes(emgfile)
print(f"Loaded {number_of_mus} MUs, {emg_length} samples, fsamp={fsamp}")


emg.save_openhdemg_module(
    emgfile=emgfile,
    path=r"C:\Users\masgh\data\openhdemg_modules",
    module_name="CANAPI_BL08_TA_R_RAMP_50",
    compresslevel=1,
    add_checksum=True,
)