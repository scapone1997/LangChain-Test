import matplotlib.pyplot as plt
import numpy as np

file_labels = ["ecg_small\n(65K)", "ecg\n(262K)", "ecg_large\n(524K)", "ecg_xlarge\n(30M)"]

data = {
    "Job 1": {
        "Hadoop3": [15791, 15956, 17173, 40093],
        "R locale": [218.21, 682.82, 1558.34, 62799.79]
    },
    "Job 2": {
        "Hadoop3": [19473, 18644, 20465, 43579],
        "R locale": [189.82, 831.70, 1509.17, 61994.06]
    },
    "Job 3": {
        "Hadoop3": [17487, 19608, 18427, 24506],
        "R locale": [139.48, 516.10, 1155.20, 56469.42]
    }
}

colors = {
    "Hadoop3": "#378add",
    "R locale": "#1d9e75"
}

fig, axes = plt.subplots(1, 3, figsize=(16, 6), sharey=True)
fig.suptitle("R vs Hadoop3 — tempi di esecuzione per job e dataset", fontsize=14, fontweight="bold")

x = np.arange(len(file_labels))
width = 0.35

yticks = [0, 10000, 20000, 30000, 40000, 50000]
ylabels = ["0", "10.000", "20.000", "30.000", "40.000", "50.000"]

for ax, (job_name, job_data) in zip(axes, data.items()):
    ax.bar(x - width/2, job_data["Hadoop3"], width,
           label="Hadoop3 (3 nodi)", color=colors["Hadoop3"])
    ax.bar(x + width/2, job_data["R locale"], width,
           label="R locale", color=colors["R locale"])

    ax.set_ylim(0, 55000)
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels)
    ax.set_title(job_name, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(file_labels, fontsize=9)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    if ax == axes[0]:
        ax.set_ylabel("Millisecondi")

axes[0].legend(loc="upper left")
fig.text(0.5, 0.01,
         "Nota: ecg_xlarge R locale = 62.800 ms — fuori scala, troncato a 55.000 ms per leggibilità",
         ha="center", fontsize=9, color="gray")

plt.tight_layout()
plt.savefig("r_vs_hadoop3.png", dpi=150, bbox_inches="tight")
plt.show()