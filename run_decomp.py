# %%
import openhdemg.library as emg

filename = "CANAPI_14TD_TA_L_RAMP_50_raw"
#filename = "CANAPI_14TD_TA_L_RAMP_50_raw_with_goodchannels"
mypath = r"C:\Users\masgh\data\openhdemg_modules"
# Load raw module
emgfile = emg.load_openhdemg_module(
    path=mypath,
    module_name=filename,
    verify_checksum=True,
)


print(emgfile.keys())
for k in ["SOURCE","FILENAME","RAW_SIGNAL","REF_SIGNAL","FSAMP","IED","EMG_LENGTH"]:
    print(k, "→", emgfile.get(k))

# %%
emgfile = emg.select_bad_channels(emgfile)

emg.save_openhdemg_module(
    emgfile=emgfile,
    path=mypath,
    module_name=filename + "_with_goodchannels"
)

# %%
# Optional: mark bad channels
# emgfile = emg.select_bad_channels(emgfile)

# Configure decomposition parameters
params = emg.ConvolutiveBSSParams()
params.n_iterations = 500
params.silhouette_threshold = 0.90
params.extension_factor = 16
params.min_spike_count = 10

# Configure filtering
decomposer = emg.EMGDecomposer()
decomposer.change_filtering_parameters(
    bandpass_enabled=True,
    bandpass_order=2,
    bandpass_lowcut=20,
    bandpass_highcut=500,
    notch_enabled=True,
    notch_freq=50.0,
    notch_width=5.0,
)

# Run decomposition
decomposer.set_decomposition_parameters(params)
decomposed = decomposer.run_decomposition(emgfile)

# Inspect
print("MUs detected:", decomposed.get("NUMBER_OF_MUS", 0))

# %%
# Plot
if decomposed.get("NUMBER_OF_MUS", 0) > 0:
    emg.plot_mupulses(
        emgfile=decomposed,
        addrefsig="REF_SIGNAL" in decomposed,
        refsig_channel=0,
    )
    emg.plot_ipts(decomposed, show_markers=True)

# Save
emg.save_openhdemg_module(
    emgfile=decomposed,
    path=mypath,
    module_name=filename + "_decomposed",
)
