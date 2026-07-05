"""生成模拟多渠道投放数据：用户触点序列、转化记录、渠道花费。

业务假设来源：
- SEM月预算8万、转化boost 1.8x：搜索广告是高意图渠道，CPC约2-5元，
  搜索用户已有明确购买意图，转化率是展示广告的2-3倍（来源：Google Ads行业基准）
- 信息流大曝光低转化：CPM约20-50元，用户被动触达，典型CTR 0.5-1.5%，
  转化路径长（来源：巨量引擎/腾讯广告投放基准）
- KOL效果延迟：内容发布后24-72小时达到传播峰值，转化链路比直投长
  （来源：克劳锐KOL营销白皮书）
- SEO低成本高留存：获客成本主要是内容和技术人力，用户主动搜索而来，
  匹配度高，留存显著优于被动触达渠道（来源：Ahrefs SEO ROI研究）
- 社群裂变质量参差：裂变带来的用户动机混杂（薅羊毛vs真实需求），
  7日留存约30-40%低于搜索渠道（来源：各社区电商公开数据）
"""
import os
import numpy as np
import pandas as pd

SEED = 42
NUM_USERS = 10000
DATE_START = "2024-07-01"
DATE_END = "2024-09-30"
OVERALL_CONVERSION_RATE = 0.25

CHANNELS = {
    "SEM": {
        "monthly_budget": 80000,
        "reach_share": 0.20,
        "position_bias": "late",
        "conversion_boost": 1.8,
        "retention_7d": 0.55,
        "retention_30d": 0.35,
        "avg_ltv": 680,
    },
    "信息流": {
        "monthly_budget": 60000,
        "reach_share": 0.30,
        "position_bias": "early",
        "conversion_boost": 0.7,
        "retention_7d": 0.40,
        "retention_30d": 0.22,
        "avg_ltv": 420,
    },
    "KOL": {
        "monthly_budget": 40000,
        "reach_share": 0.18,
        "position_bias": "middle",
        "conversion_boost": 1.2,
        "retention_7d": 0.50,
        "retention_30d": 0.30,
        "avg_ltv": 550,
    },
    "SEO": {
        "monthly_budget": 10000,
        "reach_share": 0.15,
        "position_bias": "early",
        "conversion_boost": 1.0,
        "retention_7d": 0.60,
        "retention_30d": 0.42,
        "avg_ltv": 720,
    },
    "社群裂变": {
        "monthly_budget": 20000,
        "reach_share": 0.17,
        "position_bias": "late",
        "conversion_boost": 0.9,
        "retention_7d": 0.35,
        "retention_30d": 0.18,
        "avg_ltv": 350,
    },
}


def generate_touchpoints(rng):
    start = pd.Timestamp(DATE_START)
    end = pd.Timestamp(DATE_END)
    total_days = (end - start).days

    channel_names = list(CHANNELS.keys())
    reach_probs = np.array([CHANNELS[c]["reach_share"] for c in channel_names])
    reach_probs = reach_probs / reach_probs.sum()

    records = []

    n_touchpoints_per_user = rng.choice([1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7, 8], size=NUM_USERS)

    for user_idx in range(NUM_USERS):
        user_id = f"U{user_idx:05d}"
        n_touch = n_touchpoints_per_user[user_idx]

        first_day = rng.integers(0, total_days - 14)
        touch_days = sorted(rng.integers(first_day, min(first_day + 30, total_days), size=n_touch))

        for pos_idx, day in enumerate(touch_days):
            position_ratio = pos_idx / max(n_touch - 1, 1)
            adjusted_probs = reach_probs.copy()
            for i, ch in enumerate(channel_names):
                bias = CHANNELS[ch]["position_bias"]
                if bias == "early" and position_ratio < 0.3:
                    adjusted_probs[i] *= 1.5
                elif bias == "late" and position_ratio > 0.7:
                    adjusted_probs[i] *= 1.5
                elif bias == "middle" and 0.3 <= position_ratio <= 0.7:
                    adjusted_probs[i] *= 1.3
            adjusted_probs = adjusted_probs / adjusted_probs.sum()

            channel = rng.choice(channel_names, p=adjusted_probs)
            touch_date = start + pd.Timedelta(days=int(day))
            hour = rng.choice(range(8, 23))
            touch_time = touch_date + pd.Timedelta(hours=int(hour), minutes=int(rng.integers(0, 60)))

            records.append({
                "user_id": user_id,
                "touchpoint_time": touch_time,
                "channel": channel,
                "touchpoint_order": pos_idx + 1,
            })

    return pd.DataFrame(records)


def generate_conversions(touchpoints, rng):
    user_paths = touchpoints.groupby("user_id").agg(
        n_touchpoints=("touchpoint_order", "max"),
        channels=("channel", list),
        last_touch_time=("touchpoint_time", "max"),
        last_channel=("channel", "last"),
    ).reset_index()

    conversion_probs = []
    for _, row in user_paths.iterrows():
        base_prob = OVERALL_CONVERSION_RATE
        base_prob *= min(1 + row["n_touchpoints"] * 0.08, 2.0)

        last_ch = row["last_channel"]
        base_prob *= CHANNELS[last_ch]["conversion_boost"]

        n_unique_channels = len(set(row["channels"]))
        base_prob *= 1 + n_unique_channels * 0.05

        base_prob = min(base_prob, 0.95)
        conversion_probs.append(base_prob)

    user_paths["conv_prob"] = conversion_probs
    user_paths["converted"] = (rng.random(len(user_paths)) < user_paths["conv_prob"]).astype(int)

    converted = user_paths[user_paths["converted"] == 1].copy()
    converted["conversion_time"] = converted["last_touch_time"] + pd.to_timedelta(
        rng.integers(0, 48, size=len(converted)), unit="h"
    )

    attribution_channel = []
    for _, row in converted.iterrows():
        attribution_channel.append(row["last_channel"])

    converted["first_channel"] = converted["channels"].apply(lambda x: x[0])
    converted["last_channel_conv"] = attribution_channel

    ltv_values = []
    for _, row in converted.iterrows():
        ch = row["last_channel_conv"]
        base_ltv = CHANNELS[ch]["avg_ltv"]
        ltv = max(50, rng.normal(base_ltv, base_ltv * 0.3))
        ltv_values.append(round(ltv, 2))
    converted["ltv"] = ltv_values

    has_7d = []
    has_14d = []
    has_30d = []
    for _, row in converted.iterrows():
        ch = row["last_channel_conv"]
        ret7 = CHANNELS[ch]["retention_7d"]
        has_7d.append(int(rng.random() < ret7))
        has_14d.append(int(rng.random() < (ret7 * 0.75)))
        has_30d.append(int(rng.random() < CHANNELS[ch]["retention_30d"]))
    converted["retained_7d"] = has_7d
    converted["retained_14d"] = has_14d
    converted["retained_30d"] = has_30d

    result = converted[["user_id", "conversion_time", "first_channel", "last_channel_conv",
                         "ltv", "retained_7d", "retained_14d", "retained_30d"]].copy()
    result.columns = ["user_id", "conversion_time", "first_channel", "last_channel",
                       "ltv", "retained_7d", "retained_14d", "retained_30d"]

    return result, user_paths


def generate_channel_spend():
    months = ["2024-07", "2024-08", "2024-09"]
    records = []
    for month in months:
        for ch, config in CHANNELS.items():
            records.append({
                "month": month,
                "channel": ch,
                "budget": config["monthly_budget"],
                "actual_spend": round(config["monthly_budget"] * np.random.uniform(0.85, 1.05), 2),
            })
    return pd.DataFrame(records)


def main():
    rng = np.random.default_rng(SEED)

    print("生成触点数据...")
    touchpoints = generate_touchpoints(rng)

    print("生成转化数据...")
    conversions, user_paths = generate_conversions(touchpoints, rng)

    print("生成渠道花费数据...")
    spend = generate_channel_spend()

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(output_dir, exist_ok=True)

    touchpoints.to_csv(os.path.join(output_dir, "touchpoints.csv"), index=False, encoding="utf-8-sig")
    conversions.to_csv(os.path.join(output_dir, "conversions.csv"), index=False, encoding="utf-8-sig")
    spend.to_csv(os.path.join(output_dir, "channel_spend.csv"), index=False, encoding="utf-8-sig")

    print(f"\n数据生成完成:")
    print(f"  用户数: {NUM_USERS:,}")
    print(f"  触点记录: {len(touchpoints):,}")
    print(f"  转化用户: {len(conversions):,} ({len(conversions)/NUM_USERS:.1%})")
    print(f"  平均触点数: {touchpoints.groupby('user_id').size().mean():.1f}")
    print(f"  渠道数: {len(CHANNELS)}")
    print(f"\n触点渠道分布:")
    for ch, count in touchpoints["channel"].value_counts().items():
        print(f"  {ch}: {count:,} ({count/len(touchpoints):.1%})")
    print(f"\n保存到: {output_dir}")


if __name__ == "__main__":
    main()
