# 任務 A：用公平骰子模擬中央極限定理
# 執行：python clt_simulation.py（需要 numpy、pandas、matplotlib）
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------- 1. 模擬設定 ----------
SEED = 20261227          # 亂數種子：固定後，每次執行結果都相同
GROUPS = 1000            # 每種條件重複幾組
SIZES = [1, 5, 30]       # 每組擲幾次

# 公平骰子的理論值
faces = np.arange(1, 7)
MU = faces.mean()        # 母體平均數 3.5
SIGMA = faces.std()      # 母體標準差 約 1.708

# ---------- 2. 擲骰子，算每組平均 ----------
rng = np.random.default_rng(SEED)
means = pd.DataFrame({"組別": np.arange(1, GROUPS + 1)})
raw = means.copy()
for n in SIZES:
    rolls = rng.integers(1, 7, size=(GROUPS, n))   # 1000 列（組）× n 欄（次）
    means[f"每組{n}次"] = rolls.mean(axis=1)        # 每一列算出一個平均
    cols = [f"每組{n}次_第{j}次" for j in range(1, n + 1)]
    raw = pd.concat([raw, pd.DataFrame(rolls, columns=cols)], axis=1)

means.round(4).to_csv("simulated_means.csv", index=False, encoding="utf-8-sig")
raw.to_csv("simulated_rolls.csv", index=False, encoding="utf-8-sig")

# ---------- 3. 模擬結果與理論值對照 ----------
rows = []
for n in SIZES:
    x = means[f"每組{n}次"]
    rows.append({"每組次數": n, "組數": len(x), "平均": x.mean(),
                 "理論平均": MU, "標準差": x.std(ddof=1),
                 "理論標準差": SIGMA / np.sqrt(n), "最小": x.min(), "最大": x.max()})
summary = pd.DataFrame(rows).round(3)
summary.to_csv("summary.csv", index=False, encoding="utf-8-sig")
print(f"亂數種子 = {SEED}，每種條件 {GROUPS} 組")
print(summary.to_string(index=False))

# ---------- 4. 畫圖 ----------
installed = {f.name for f in font_manager.fontManager.ttflist}
for name in ["Microsoft JhengHei", "PingFang TC", "Heiti TC",
             "Noto Sans CJK TC", "Noto Sans CJK JP"]:
    if name in installed:
        plt.rcParams["font.family"] = name
        break
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False})

BAR, LINE, INK = "#2a78d6", "#0b0b0b", "#52514e"
WIDTH = {1: 1.0, 5: 0.2, 30: 0.1}   # 直方圖每一格的寬度

def draw(ax, n, density):
    x, w = means[f"每組{n}次"], WIDTH[n]
    # 格子以 3.5 對稱，且邊界不會剛好落在可能的平均值上
    k = int(np.ceil(2.6 / w))
    shift = 0 if n == 1 else w / 2
    edges = 3.5 + shift + w * np.arange(-k - 1, k + 1)
    if n == 5:
        edges = edges - w / 2       # 每組 5 次的平均是 0.2 的倍數
    ax.hist(x, bins=edges, density=density, color=BAR, edgecolor="white", linewidth=1)
    ax.axvline(MU, color=INK, linestyle="--", linewidth=1.2, label="母體平均數 3.5")
    if n > 1:                       # 疊上理論常態曲線 N(μ, σ²/n)
        se = SIGMA / np.sqrt(n)
        t = np.linspace(1, 6, 500)
        y = np.exp(-(t - MU) ** 2 / (2 * se ** 2)) / (se * np.sqrt(2 * np.pi))
        ax.plot(t, y if density else y * GROUPS * w, color=LINE, linewidth=2,
                label="理論常態曲線")
    ax.set_xlim(0.4, 6.6)
    ax.set_xticks(range(1, 7))
    ax.set_xlabel("骰子點數" if n == 1 else "每組的平均點數")

# 三張單獨的圖：縱軸是組數
for n in SIZES:
    fig, ax = plt.subplots(figsize=(8, 5))
    draw(ax, n, density=False)
    ax.margins(y=0.15)
    ax.set_ylabel("組數")
    sd = means[f"每組{n}次"].std(ddof=1)
    ax.set_title(f"每組擲 {n} 次，共 {GROUPS:,} 組（標準差 {sd:.2f}）", loc="left", pad=34)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2, fontsize=11)
    fig.tight_layout()
    fig.savefig(f"hist_n{n}.png", dpi=160)
    plt.close(fig)

# 一張比較圖：三格共用橫軸與縱軸，縱軸用密度才能公平比較
fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True, sharey=True)
for ax, n in zip(axes, SIZES):
    draw(ax, n, density=True)
    ax.set_ylabel("密度")
    ax.set_title(f"每組擲 {n} 次", loc="left")
    if n != SIZES[-1]:
        ax.set_xlabel("")
handles, labels = axes[1].get_legend_handles_labels()
fig.suptitle("每組次數越多，樣本平均數越集中", x=0.09, ha="left", fontsize=16)
fig.legend(handles, labels, frameon=False, loc="upper left", bbox_to_anchor=(0.08, 0.965), ncols=2)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("comparison.png", dpi=160)
