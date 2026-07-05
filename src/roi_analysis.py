"""渠道ROI分析：CAC、LTV/CAC、留存率计算。"""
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
    conversions = pd.read_csv(os.path.join(data_dir, "conversions.csv"), encoding="utf-8-sig")
    spend = pd.read_csv(os.path.join(data_dir, "channel_spend.csv"), encoding="utf-8-sig")
    attribution = pd.read_csv(
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "attribution_comparison.csv"),
        encoding="utf-8-sig",
    )
    return conversions, spend, attribution


def compute_channel_roi(conversions, spend, attribution):
    """基于线性归因计算各渠道的CAC和LTV/CAC。"""
    total_spend = spend.groupby("channel")["actual_spend"].sum().reset_index()
    total_spend.columns = ["channel", "total_spend"]

    channel_ltv = conversions.groupby("last_channel")["ltv"].agg(["mean", "sum", "count"]).reset_index()
    channel_ltv.columns = ["channel", "avg_ltv", "total_ltv", "raw_conversions"]

    roi = attribution[["channel", "linear"]].copy()
    roi.columns = ["channel", "attributed_conversions"]
    roi = roi.merge(total_spend, on="channel")
    roi = roi.merge(channel_ltv, on="channel", how="left")

    roi["cac"] = (roi["total_spend"] / roi["attributed_conversions"]).round(2)
    roi["ltv_cac_ratio"] = (roi["avg_ltv"] / roi["cac"]).round(2)
    roi["roi_pct"] = ((roi["total_ltv"] - roi["total_spend"]) / roi["total_spend"] * 100).round(1)

    return roi


def compute_retention(conversions):
    """按归因渠道计算留存率。"""
    retention = conversions.groupby("last_channel").agg(
        n_users=("user_id", "count"),
        retained_7d=("retained_7d", "sum"),
        retained_14d=("retained_14d", "sum"),
        retained_30d=("retained_30d", "sum"),
    ).reset_index()

    retention["retention_7d"] = (retention["retained_7d"] / retention["n_users"] * 100).round(1)
    retention["retention_14d"] = (retention["retained_14d"] / retention["n_users"] * 100).round(1)
    retention["retention_30d"] = (retention["retained_30d"] / retention["n_users"] * 100).round(1)

    return retention


def plot_roi_comparison(roi, output_dir):
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    channels = roi["channel"]
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]

    ax = axes[0]
    bars = ax.bar(channels, roi["cac"], color=colors, alpha=0.85)
    ax.set_ylabel("CAC (元)", fontsize=12)
    ax.set_title("各渠道获客成本 (CAC)", fontsize=13, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, roi["cac"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                f"{val:.0f}", ha="center", fontsize=10)

    ax = axes[1]
    bars = ax.bar(channels, roi["ltv_cac_ratio"], color=colors, alpha=0.85)
    ax.axhline(y=3, color="red", linestyle="--", linewidth=1.5, label="健康线(3x)")
    ax.axhline(y=1, color="orange", linestyle="--", linewidth=1.5, label="盈亏线(1x)")
    ax.set_ylabel("LTV/CAC", fontsize=12)
    ax.set_title("各渠道LTV/CAC比值", fontsize=13, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, roi["ltv_cac_ratio"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                f"{val:.1f}x", ha="center", fontsize=10)

    ax = axes[2]
    bars = ax.bar(channels, roi["roi_pct"], color=colors, alpha=0.85)
    ax.axhline(y=0, color="red", linestyle="-", linewidth=1)
    ax.set_ylabel("ROI (%)", fontsize=12)
    ax.set_title("各渠道投放ROI", fontsize=13, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, roi["roi_pct"]):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + (5 if val >= 0 else -15),
                f"{val:.0f}%", ha="center", fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "roi_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_retention_curves(retention, output_dir):
    fig, ax = plt.subplots(figsize=(10, 6))
    channels = retention["last_channel"]
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]
    days = [0, 7, 14, 30]

    for i, (_, row) in enumerate(retention.iterrows()):
        rates = [100, row["retention_7d"], row["retention_14d"], row["retention_30d"]]
        ax.plot(days, rates, "o-", label=row["last_channel"], color=colors[i], linewidth=2, markersize=8)

    ax.set_xlabel("天数", fontsize=12)
    ax.set_ylabel("留存率 (%)", fontsize=12)
    ax.set_title("各渠道用户留存曲线", fontsize=14, fontweight="bold")
    ax.set_xticks(days)
    ax.set_xticklabels(["D0\n(转化)", "D7", "D14", "D30"])
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)
    ax.set_ylim(0, 105)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "retention_curves.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_spend_vs_roi(roi, output_dir):
    fig, ax = plt.subplots(figsize=(10, 7))
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]

    for i, (_, row) in enumerate(roi.iterrows()):
        ax.scatter(row["total_spend"], row["ltv_cac_ratio"],
                   s=row["attributed_conversions"] * 0.8,
                   c=colors[i], alpha=0.7, edgecolors="black", linewidth=0.5)
        ax.annotate(row["channel"],
                    (row["total_spend"], row["ltv_cac_ratio"]),
                    fontsize=12, fontweight="bold",
                    xytext=(10, 10), textcoords="offset points")

    ax.axhline(y=3, color="red", linestyle="--", alpha=0.5, label="健康线(3x)")
    ax.axhline(y=1, color="orange", linestyle="--", alpha=0.5, label="盈亏线(1x)")
    ax.set_xlabel("总花费 (元)", fontsize=12)
    ax.set_ylabel("LTV/CAC", fontsize=12)
    ax.set_title("渠道花费 vs LTV/CAC（气泡大小=归因转化数）", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "spend_vs_roi.png"), dpi=150, bbox_inches="tight")
    plt.close()


def export_to_sqlite(conversions, roi, retention, output_dir):
    """导入SQLite，用SQL做渠道分析查询。"""
    import sqlite3
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    db_path = os.path.join(data_dir, "attribution.db")
    conn = sqlite3.connect(db_path)

    touchpoints = pd.read_csv(os.path.join(data_dir, "touchpoints.csv"), encoding="utf-8-sig")
    spend = pd.read_csv(os.path.join(data_dir, "channel_spend.csv"), encoding="utf-8-sig")
    touchpoints.to_sql("touchpoints", conn, if_exists="replace", index=False)
    conversions.to_sql("conversions", conn, if_exists="replace", index=False)
    spend.to_sql("channel_spend", conn, if_exists="replace", index=False)
    roi.to_sql("channel_roi", conn, if_exists="replace", index=False)

    print(f"\nSQL验证查询:")

    print("\n  -- 各渠道平均触点到转化的路径长度")
    q1 = """
    SELECT t.channel,
           COUNT(DISTINCT t.user_id) AS users,
           ROUND(AVG(t.touchpoint_order), 1) AS avg_position,
           COUNT(*) AS total_touches
    FROM touchpoints t
    JOIN conversions c ON t.user_id = c.user_id
    GROUP BY t.channel
    ORDER BY avg_position
    """
    for _, row in pd.read_sql(q1, conn).iterrows():
        print(f"     {row['channel']} | {row['users']}人 | 平均位置{row['avg_position']} | {row['total_touches']}次触达")

    print("\n  -- 多触点用户 vs 单触点用户的转化率")
    q2 = """
    SELECT CASE WHEN touch_count = 1 THEN '单触点'
                WHEN touch_count <= 3 THEN '2-3触点'
                ELSE '4+触点' END AS touch_group,
           COUNT(*) AS users,
           SUM(converted) AS conversions,
           ROUND(AVG(converted) * 100, 1) AS conv_rate
    FROM (
        SELECT t.user_id,
               COUNT(*) AS touch_count,
               CASE WHEN c.user_id IS NOT NULL THEN 1 ELSE 0 END AS converted
        FROM (SELECT user_id, COUNT(*) AS cnt FROM touchpoints GROUP BY user_id) t2
        JOIN touchpoints t ON t.user_id = t2.user_id
        LEFT JOIN conversions c ON t.user_id = c.user_id
        GROUP BY t.user_id
    )
    GROUP BY touch_group
    ORDER BY conv_rate
    """
    for _, row in pd.read_sql(q2, conn).iterrows():
        print(f"     {row['touch_group']} | {row['users']}人 | 转化{row['conversions']} | 转化率{row['conv_rate']}%")

    conn.close()
    print(f"\n  SQLite数据库: {db_path}")


def main():
    conversions, spend, attribution = load_data()

    print("计算渠道ROI...")
    roi = compute_channel_roi(conversions, spend, attribution)

    print("计算留存率...")
    retention = compute_retention(conversions)

    print("\n" + "=" * 70)
    print("渠道ROI分析")
    print("=" * 70)
    print(f"{'渠道':<10} {'花费':>10} {'归因转化':>10} {'CAC':>8} {'平均LTV':>10} {'LTV/CAC':>8} {'ROI':>8}")
    print("-" * 70)
    for _, row in roi.iterrows():
        print(f"{row['channel']:<10} {row['total_spend']:>10,.0f} {row['attributed_conversions']:>10.0f} "
              f"{row['cac']:>8.0f} {row['avg_ltv']:>10.0f} {row['ltv_cac_ratio']:>8.1f}x {row['roi_pct']:>7.0f}%")

    print(f"\n{'='*70}")
    print("留存率分析")
    print("=" * 70)
    print(f"{'渠道':<10} {'用户数':>8} {'7日留存':>10} {'14日留存':>10} {'30日留存':>10}")
    print("-" * 70)
    for _, row in retention.iterrows():
        print(f"{row['last_channel']:<10} {row['n_users']:>8} {row['retention_7d']:>9.1f}% "
              f"{row['retention_14d']:>9.1f}% {row['retention_30d']:>9.1f}%")

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    roi.to_csv(os.path.join(output_dir, "channel_roi.csv"), index=False, encoding="utf-8-sig")
    retention.to_csv(os.path.join(output_dir, "channel_retention.csv"), index=False, encoding="utf-8-sig")

    print("\n生成可视化...")
    plot_roi_comparison(roi, output_dir)
    plot_retention_curves(retention, output_dir)
    plot_spend_vs_roi(roi, output_dir)

    print("\n导入SQLite...")
    export_to_sqlite(conversions, roi, retention, output_dir)

    best_channel = roi.loc[roi["ltv_cac_ratio"].idxmax(), "channel"]
    worst_channel = roi.loc[roi["ltv_cac_ratio"].idxmin(), "channel"]
    best_retention = retention.loc[retention["retention_30d"].idxmax(), "last_channel"]

    print(f"\n关键结论:")
    print(f"  LTV/CAC最优渠道: {best_channel}")
    print(f"  LTV/CAC最差渠道: {worst_channel}")
    print(f"  30日留存最优渠道: {best_retention}")

    print(f"\n产出文件:")
    print(f"  渠道ROI数据: {os.path.join(output_dir, 'channel_roi.csv')}")
    print(f"  留存数据: {os.path.join(output_dir, 'channel_retention.csv')}")
    print(f"  ROI对比图: {os.path.join(output_dir, 'roi_comparison.png')}")
    print(f"  留存曲线: {os.path.join(output_dir, 'retention_curves.png')}")
    print(f"  花费vs ROI: {os.path.join(output_dir, 'spend_vs_roi.png')}")


if __name__ == "__main__":
    main()
