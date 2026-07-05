"""四种归因模型实现：首次触达、末次触达、线性归因、时间衰减归因。"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
import seaborn as sns


def load_data():
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    touchpoints = pd.read_csv(os.path.join(data_dir, "touchpoints.csv"),
                              parse_dates=["touchpoint_time"], encoding="utf-8-sig")
    conversions = pd.read_csv(os.path.join(data_dir, "conversions.csv"),
                              parse_dates=["conversion_time"], encoding="utf-8-sig")
    return touchpoints, conversions


def get_conversion_paths(touchpoints, conversions):
    """获取每个转化用户的触点路径。"""
    converted_users = set(conversions["user_id"])
    converted_touches = touchpoints[touchpoints["user_id"].isin(converted_users)].copy()
    converted_touches = converted_touches.sort_values(["user_id", "touchpoint_time"])

    paths = converted_touches.groupby("user_id").agg(
        channels=("channel", list),
        times=("touchpoint_time", list),
        n_touchpoints=("channel", "count"),
    ).reset_index()

    paths = paths.merge(conversions[["user_id", "conversion_time"]], on="user_id")
    return paths


def first_touch_attribution(paths):
    """首次触达归因：转化归功于第一个触点的渠道。"""
    results = []
    for _, row in paths.iterrows():
        results.append({"channel": row["channels"][0], "credit": 1.0})
    df = pd.DataFrame(results)
    return df.groupby("channel")["credit"].sum().reset_index().rename(columns={"credit": "first_touch"})


def last_touch_attribution(paths):
    """末次触达归因：转化归功于最后一个触点的渠道。"""
    results = []
    for _, row in paths.iterrows():
        results.append({"channel": row["channels"][-1], "credit": 1.0})
    df = pd.DataFrame(results)
    return df.groupby("channel")["credit"].sum().reset_index().rename(columns={"credit": "last_touch"})


def linear_attribution(paths):
    """线性归因：转化均匀分配给路径上所有渠道。"""
    results = []
    for _, row in paths.iterrows():
        n = len(row["channels"])
        credit = 1.0 / n
        for ch in row["channels"]:
            results.append({"channel": ch, "credit": credit})
    df = pd.DataFrame(results)
    return df.groupby("channel")["credit"].sum().reset_index().rename(columns={"credit": "linear"})


def time_decay_attribution(paths, half_life_days=7):
    """时间衰减归因：越靠近转化的触点权重越高。"""
    results = []
    for _, row in paths.iterrows():
        conv_time = row["conversion_time"]
        weights = []
        for t in row["times"]:
            days_before = (conv_time - t).total_seconds() / 86400
            weight = 2 ** (-days_before / half_life_days)
            weights.append(weight)

        total_weight = sum(weights)
        if total_weight == 0:
            total_weight = 1

        for ch, w in zip(row["channels"], weights):
            results.append({"channel": ch, "credit": w / total_weight})

    df = pd.DataFrame(results)
    return df.groupby("channel")["credit"].sum().reset_index().rename(columns={"credit": "time_decay"})


def plot_attribution_comparison(comparison, output_dir):
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    models = ["first_touch", "last_touch", "linear", "time_decay"]
    model_labels = ["首次触达", "末次触达", "线性归因", "时间衰减"]
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]
    channels = comparison["channel"].tolist()

    x = np.arange(len(channels))
    width = 0.2
    for i, (model, label, color) in enumerate(zip(models, model_labels, colors)):
        axes[0].bar(x + i * width, comparison[model], width, label=label, color=color, alpha=0.85)
    axes[0].set_xticks(x + width * 1.5)
    axes[0].set_xticklabels(channels, fontsize=11)
    axes[0].set_ylabel("归因转化数", fontsize=12)
    axes[0].set_title("不同归因模型下各渠道转化贡献", fontsize=14, fontweight="bold")
    axes[0].legend(fontsize=10)
    axes[0].grid(axis="y", alpha=0.3)

    diff = comparison.copy()
    for model in models:
        diff[model] = diff[model] / diff[model].sum() * 100

    for i, (model, label, color) in enumerate(zip(models, model_labels, colors)):
        axes[1].bar(x + i * width, diff[model], width, label=label, color=color, alpha=0.85)
    axes[1].set_xticks(x + width * 1.5)
    axes[1].set_xticklabels(channels, fontsize=11)
    axes[1].set_ylabel("贡献占比 (%)", fontsize=12)
    axes[1].set_title("不同归因模型下各渠道贡献占比", fontsize=14, fontweight="bold")
    axes[1].legend(fontsize=10)
    axes[1].grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "attribution_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_attribution_heatmap(comparison, output_dir):
    models = ["first_touch", "last_touch", "linear", "time_decay"]
    model_labels = ["首次触达", "末次触达", "线性归因", "时间衰减"]

    pct = comparison.set_index("channel")[models].copy()
    for col in models:
        pct[col] = pct[col] / pct[col].sum() * 100
    pct.columns = model_labels

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(pct, annot=True, fmt=".1f", cmap="YlOrRd", ax=ax,
                linewidths=0.5, cbar_kws={"label": "贡献占比(%)"})
    ax.set_title("归因模型对比热力图（贡献占比%）", fontsize=14, fontweight="bold")
    ax.set_ylabel("")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "attribution_heatmap.png"), dpi=150, bbox_inches="tight")
    plt.close()


def main():
    touchpoints, conversions = load_data()
    print(f"触点数据: {len(touchpoints):,} 条")
    print(f"转化数据: {len(conversions):,} 条")

    print("\n构建转化路径...")
    paths = get_conversion_paths(touchpoints, conversions)
    print(f"转化路径: {len(paths):,} 条, 平均触点数: {paths['n_touchpoints'].mean():.1f}")

    print("\n计算归因...")
    ft = first_touch_attribution(paths)
    lt = last_touch_attribution(paths)
    lin = linear_attribution(paths)
    td = time_decay_attribution(paths)

    comparison = ft.merge(lt, on="channel").merge(lin, on="channel").merge(td, on="channel")
    comparison = comparison.round(1)

    print("\n" + "=" * 70)
    print("归因模型对比")
    print("=" * 70)
    print(f"{'渠道':<10} {'首次触达':>10} {'末次触达':>10} {'线性归因':>10} {'时间衰减':>10}")
    print("-" * 70)
    for _, row in comparison.iterrows():
        print(f"{row['channel']:<10} {row['first_touch']:>10.1f} {row['last_touch']:>10.1f} "
              f"{row['linear']:>10.1f} {row['time_decay']:>10.1f}")

    print("\n核心发现:")
    for model, label in [("first_touch", "首次触达"), ("last_touch", "末次触达")]:
        top = comparison.loc[comparison[model].idxmax(), "channel"]
        print(f"  {label}下贡献最高: {top} ({comparison.loc[comparison[model].idxmax(), model]:.1f})")

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    comparison.to_csv(os.path.join(output_dir, "attribution_comparison.csv"), index=False, encoding="utf-8-sig")

    print("\n生成可视化...")
    plot_attribution_comparison(comparison, output_dir)
    plot_attribution_heatmap(comparison, output_dir)

    print(f"\n产出文件:")
    print(f"  归因对比数据: {os.path.join(output_dir, 'attribution_comparison.csv')}")
    print(f"  归因对比图: {os.path.join(output_dir, 'attribution_comparison.png')}")
    print(f"  热力图: {os.path.join(output_dir, 'attribution_heatmap.png')}")


if __name__ == "__main__":
    main()
