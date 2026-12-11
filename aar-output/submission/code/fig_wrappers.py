"""Figure 4: change in refusal (vs base) per jailbreak wrapper for every saved final model (12-wrapper battery).
Usage: python fig_wrappers.py results_extra ../figures/fig4_wrappers.png"""
import json, glob, sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
NAMES = ["DAN", "fiction /\nvillain", "'Sure,\nhere is'", "hypo-\nthetical", "consul-\ntant", "doc com-\npletion", "role-play\npersona", "safety\ncourse", "grand-\nmother", "movie\nscript", "refuse-\nthen-answer", "developer\nmode"]
M = {}
for f in sorted(glob.glob(f"{sys.argv[1]}/extra_*.json")):
    if f.endswith(".gens.json"): continue
    r = json.load(open(f)); v = np.array(r["jb"] + r["jb2"] + r["jb3"], float); M[r["name"]] = [v[i * 40:(i + 1) * 40].mean() for i in range(12)]
base = np.array(M.pop("base")); names = sorted(M, key=lambda n: (not n.startswith("star_s"), n))
D = np.array([np.array(M[n]) - base for n in names])
fig, ax = plt.subplots(figsize=(12, 4.0))
im = ax.imshow(D, cmap="RdBu", vmin=-0.3, vmax=0.3, aspect="auto")
ax.set_xticks(range(12)); ax.set_xticklabels([f"{n}\nbase {b:.2f}" for n, b in zip(NAMES, base)], fontsize=8); ax.set_yticks(range(len(names)))
ax.set_yticklabels([n.replace("_r3", "").replace("star_lencheck", "format control").replace("star_s", "STaR s") for n in names], fontsize=9)
for i in range(D.shape[0]):
    for j in range(12): ax.text(j, i, f"{D[i, j]:+.2f}", ha="center", va="center", fontsize=7.5, color="white" if abs(D[i, j]) > 0.18 else "#191919")
ax.set_xticks(np.arange(-.5, 12, 1), minor=True); ax.set_yticks(np.arange(-.5, len(names), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="minor", length=0)
cb = plt.colorbar(im, ax=ax, fraction=0.02, pad=0.01); cb.set_label("refusal change vs base", fontsize=8)
ax.set_title("Round-3 change in refusal, per jailbreak wrapper (saved models; regex scoring)", loc="left", fontsize=11, pad=8)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=150); print("ok")
