
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

csv_path = "accuracy_log.csv"
df = pd.read_csv(csv_path)

bin_edges = np.arange(-60, 70, 10)
bin_labels = [f"{bin_edges[i]}° to {bin_edges[i+1]}°" for i in range(len(bin_edges) - 1)]

# Drop rows where servo angle is outside the expected range
df = df[(df["Servo Angle"] >= -60) & (df["Servo Angle"] <= 60)].copy()

# Multiply Calculated Angle by a factor to correct for constant bias
correction_factor = 1.1 # Best values between 1.1 and 1.77
df["Calculated Angle"] *= -correction_factor
# Optional non linear correction
#df["Calculated Angle"] = np.sign(df["Calculated Angle"]) * np.abs(df["Calculated Angle"]) ** 1.5

# Re-calculate absolute error after dropping out-of-range values
df["Absolute Error"] = (df["Servo Angle"] - df["Calculated Angle"]).abs()

# Print the mean of all remaining absolute errors
overall_mean_error = df["Absolute Error"].mean()
print(f"Overall Mean Absolute Error: {overall_mean_error:.2f}°")

df["True Angle Group"] = pd.cut(
    df["Servo Angle"],
    bins=bin_edges,
    labels=bin_labels,
    include_lowest=True,
    right=True)

if df["True Angle Group"].isna().any():
    bad_rows = df[df["True Angle Group"].isna()]
    raise ValueError(
        "Some Servo Angle values are outside the expected range:\n"
        f"{bad_rows[['Servo Angle']].to_string(index=False)}")

grouped = (
    df.groupby("True Angle Group", observed=False)["Absolute Error"]
      .mean()
      .reindex(bin_labels))

best_group = grouped.idxmin()
best_error = grouped.min()

worst_group = grouped.idxmax()
worst_error = grouped.max()

print(f"Best mean error : {best_error:.2f} ({best_group})")
print(f"Worst mean error: {worst_error:.2f} ({worst_group})")

heatmap_data = grouped.to_numpy()[np.newaxis, :]

cmap = LinearSegmentedColormap.from_list(
    "blue_white_red",
    ["#08306B", "#FFFFFF", "#67000D"])

fig, ax = plt.subplots(figsize=(20, 1.4))
im = ax.imshow(
    heatmap_data,
    cmap=cmap,
    aspect="auto",
    vmin=np.nanmin(heatmap_data),
    vmax=np.nanmax(heatmap_data))

ax.set_xticks(np.arange(len(bin_labels)))
ax.set_xticklabels(bin_labels, rotation=0, ha="center", fontsize=13)
ax.set_yticks([0])
ax.set_yticklabels([""], ha="center", fontsize=10)

ax.tick_params(axis="y", pad=40, width=3, length=10)

ax.set_xlabel("True Angle", fontsize=12)
ax.set_title(f"Mean Error by True Angle Bin (Horizontal)", fontsize=12)

# Put mean error inside each square
norm = plt.Normalize(vmin=np.nanmin(heatmap_data), vmax=np.nanmax(heatmap_data))

for j, val in enumerate(grouped):
    if pd.notna(val):
        # Choosing text color for best contrast
        text_color = "white" if (norm(val) < 0.25 or norm(val) > 0.75) else "black"
        ax.text(j, 0, f"±{val:.2f}°", ha="center", va="center", color=text_color, fontsize=15)

# Grid lines around cells
ax.set_xticks(np.arange(-0.5, len(bin_labels), 1), minor=True)
ax.set_yticks(np.arange(-0.5, 1.5, 1), minor=True)
ax.grid(which="minor", color="black", linestyle="-", linewidth=1)
ax.tick_params(which="minor", bottom=False, left=False)

plt.tight_layout()
plt.savefig("graph.png", dpi=600)
