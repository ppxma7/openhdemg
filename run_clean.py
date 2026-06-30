import numpy as np
import pandas as pd
import openhdemg.library as emg
from openhdemg.ui import run_bss_mu_editor

# ------------------------------------------------------------
# 1. Load your decomposed module
# ------------------------------------------------------------
mypath = r"C:\Users\masgh\data\openhdemg_modules"
module_name = "CANAPI_14TD_TA_L_RAMP_50_raw_decomposed"

emgfile = emg.load_openhdemg_module(
    path=mypath,
    module_name=module_name,
    verify_checksum=True,
)

# ------------------------------------------------------------
# 2. Extract decomposition parameters
# ------------------------------------------------------------
decomp_params = emgfile["DECOMPOSITION_PARAMETERS"]
extension_factor = int(decomp_params["extension_factor"])
eigenvalue_percentile = float(decomp_params["eigenvalue_percentile"])

# ------------------------------------------------------------
# 3. Rebuild preprocessing pipeline used during decomposition
# ------------------------------------------------------------
working_emgfile = emgfile

# Band-pass filtering (if used)
bp = decomp_params["bandpass_filtering"]
if bp["enabled"]:
    working_emgfile = emg.filter_rawemg(
        emgfile=working_emgfile,
        order=bp["order"],
        lowcut=bp["lowcut"],
        highcut=bp["highcut"],
    )

# Extract EMG signal (channels × samples)
emg_sig = working_emgfile["RAW_SIGNAL"].to_numpy(dtype=np.float64).T

# Power-line harmonics removal (if used)
pl = decomp_params["powerline_harmonics"]
if pl["enabled"]:
    emg_sig = emg.remove_powerline_harmonics(
        sig=emg_sig,
        fsamp=emgfile["FSAMP"],
        notch_freq=pl["notch_freq"],
        notch_width=pl["notch_width"],
    )

# Bad-channel exclusion (if used)
if decomp_params["exclude_bad_channels"]:
    good_channels = emgfile.get("GOOD_CHANNELS", None)
    if good_channels is not None:
        good_idx = sorted(int(ch) for ch, ok in good_channels.items() if ok)
        emg_sig = emg_sig[good_idx, :]

# ------------------------------------------------------------
# 4. Prepare extended, centered, whitened signal
# ------------------------------------------------------------
e_sig = emg.extend_emg_signal(sig=emg_sig, ext_fact=extension_factor)
e_sig = e_sig - np.mean(e_sig, axis=1, keepdims=True)

e_w_sig = emg.svd_whitening(
    e_sig=e_sig,
    eigenvalue_percentile=eigenvalue_percentile,
)

# Align with original sample indexes
e_w_sig = np.pad(
    e_w_sig,
    ((0, 0), (extension_factor, 0)),
    mode="constant",
    constant_values=0,
)

# ------------------------------------------------------------
# 5. Launch the cleaning UI
# ------------------------------------------------------------
edited_emgfile, mus_to_delete = run_bss_mu_editor(
    emgfile=emgfile,
    e_w_sig=e_w_sig,
    refsig_channel=0,
)

# ------------------------------------------------------------
# 6. Delete MUs marked in the UI
# ------------------------------------------------------------
if mus_to_delete:
    edited_emgfile = emg.delete_mus(
        edited_emgfile,
        munumber=mus_to_delete,
        if_single_mu="remove",
    )

# ------------------------------------------------------------
# 7. Duplicate removal (if enabled)
# ------------------------------------------------------------
dup = decomp_params["duplicate_removal"]
if dup["enabled"]:
    edited_emgfile = emg.remove_duplicates_within(
        emgfile=edited_emgfile,
        correlation_max_lag=dup["correlation_max_lag"],
        peak_window_half_width=dup["peak_window_half_width"],
        duplicate_threshold=dup["duplicate_threshold"],
        which=dup["which"],
    )

# ------------------------------------------------------------
# 8. Recompute SIL for all remaining MUs
# ------------------------------------------------------------
sil_values = []
for mu in range(edited_emgfile["NUMBER_OF_MUS"]):
    sil = emg.compute_sil(
        ipts=edited_emgfile["IPTS"][mu],
        mupulses=edited_emgfile["MUPULSES"][mu],
        compute_on_peaks_only=True,
    )
    sil_values.append(sil)

edited_emgfile["ACCURACY"] = pd.DataFrame(sil_values)

# ------------------------------------------------------------
# 9. Recompute binary MU firings
# ------------------------------------------------------------
edited_emgfile["BINARY_MUS_FIRING"] = emg.create_binary_firings(
    emg_length=edited_emgfile["EMG_LENGTH"],
    number_of_mus=edited_emgfile["NUMBER_OF_MUS"],
    mupulses=edited_emgfile["MUPULSES"],
)

# ------------------------------------------------------------
# 10. Standardise + Save
# ------------------------------------------------------------
edited_emgfile = emg.standardise_emgfile_dtypes(edited_emgfile)

emg.save_openhdemg_module(
    emgfile=edited_emgfile,
    path=mypath,
    module_name=module_name + "_cleaned",
)
