import os
import pandas as pd
import openhdemg.library as emg
import matplotlib.pyplot as plt

mypath = r"C:\Users\masgh\data\openhdemg_modules"
module_name = "CANAPI_14TD_TA_L_RAMP_50_raw_decomposed_cleaned"

emgfile = emg.load_openhdemg_module(
    path=mypath,
    module_name=module_name,
    verify_checksum=True,
)

module_dir = os.path.join(mypath, module_name)
save_dir = os.path.join(module_dir, "plots")
os.makedirs(save_dir, exist_ok=True)
print(f"Saving plots to: {save_dir}")

# IPTS stacked
fig = emg.plot_ipts(
    emgfile,
    show_markers=True,
    timeinseconds=True,
    figsize=[20, 15],
    tight_layout=True,
    showimmediately=False,
)
fig.savefig(os.path.join(save_dir, "ipts_stacked.png"), dpi=300)

# MUAPs
sorted_rawemg = emg.sort_rawemg(emgfile)
sta_dict = emg.sta(emgfile, sorted_rawemg, firings="all", timewindow=50)

# for mu in sta_dict:
#     fig = emg.plot_muaps(sta_dict[mu], showimmediately=False)
#     fig.savefig(os.path.join(save_dir, f"muaps_mu{mu}.png"), dpi=300)
#     plt.close(fig)
    
# Smoothed discharge rate, stacked, with raw force trace overlaid
svr_result = emg.compute_svr(emgfile)
smoothfits = pd.DataFrame(svr_result["gensvr"]).transpose()

# line2d_kwargs_ax1 = {
#     "linestyle": "None",
#     "alpha": 0.1,
# }

line2d_kwargs_ax1 = {
    "linewidth": 2,

}
line2d_kwargs_ax2 = {"alpha": 0.2}

fig = emg.plot_smoothed_dr(
    emgfile,
    smoothfits,
    timeinseconds=True,
    addidr=True,
    addrefsig=True,
    stack=True,
    figsize=[20, 15],
    line2d_kwargs_ax1=line2d_kwargs_ax1,
    line2d_kwargs_ax2=line2d_kwargs_ax2,
    showimmediately=False,
)
fig.savefig(os.path.join(save_dir, "smoothed_dr_with_force.png"), dpi=600)


print("All plots saved.")