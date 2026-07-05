"""生成完整的归因分析HTML报告。"""
import os
import base64
import pandas as pd


def img_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def load_all_data(output_dir):
    data = {}
    data["attribution"] = pd.read_csv(
        os.path.join(output_dir, "attribution_comparison.csv"), encoding="utf-8-sig"
    )
    data["roi"] = pd.read_csv(
        os.path.join(output_dir, "channel_roi.csv"), encoding="utf-8-sig"
    )
    data["retention"] = pd.read_csv(
        os.path.join(output_dir, "channel_retention.csv"), encoding="utf-8-sig"
    )

    data["images"] = {}
    for name in ["attribution_comparison", "attribution_heatmap",
                  "roi_comparison", "retention_curves", "spend_vs_roi"]:
        img_path = os.path.join(output_dir, f"{name}.png")
        if os.path.exists(img_path):
            data["images"][name] = img_to_base64(img_path)
    return data


def generate_recommendations(data):
    roi = data["roi"]
    retention = data["retention"]

    best_ltv_cac = roi.loc[roi["ltv_cac_ratio"].idxmax()]
    worst_ltv_cac = roi.loc[roi["ltv_cac_ratio"].idxmin()]
    best_retention = retention.loc[retention["retention_30d"].idxmax()]
    worst_retention = retention.loc[retention["retention_30d"].idxmin()]

    recs = []

    recs.append({
        "action": "加大投入",
        "channel": best_ltv_cac["channel"],
        "reason": f"LTV/CAC比值{best_ltv_cac['ltv_cac_ratio']:.1f}x，远超健康线3x，"
                  f"30日留存{retention.loc[retention['last_channel']==best_ltv_cac['channel'], 'retention_30d'].values[0]:.1f}%，"
                  f"当前月预算仅{best_ltv_cac['total_spend']/3:,.0f}元，有大量增长空间",
        "suggestion": "月预算从当前水平提升50-100%，重点投入长尾关键词和内容优化",
    })

    high_roi_channels = roi[roi["ltv_cac_ratio"] >= 3].sort_values("ltv_cac_ratio", ascending=False)
    for _, row in high_roi_channels.iterrows():
        if row["channel"] == best_ltv_cac["channel"]:
            continue
        recs.append({
            "action": "保持投入",
            "channel": row["channel"],
            "reason": f"LTV/CAC={row['ltv_cac_ratio']:.1f}x，高于健康线，ROI={row['roi_pct']:.0f}%",
            "suggestion": "维持当前预算水平，持续优化转化漏斗",
        })

    if worst_ltv_cac["ltv_cac_ratio"] < 3:
        recs.append({
            "action": "优化或缩减",
            "channel": worst_ltv_cac["channel"],
            "reason": f"LTV/CAC仅{worst_ltv_cac['ltv_cac_ratio']:.1f}x，低于健康线3x，"
                      f"且30日留存{retention.loc[retention['last_channel']==worst_ltv_cac['channel'], 'retention_30d'].values[0]:.1f}%偏低",
            "suggestion": "缩减20-30%预算，把节省的预算转移到高ROI渠道；同时优化落地页和定向策略",
        })

    if worst_retention["retention_30d"] < 25:
        ch = worst_retention["last_channel"]
        if ch != worst_ltv_cac["channel"]:
            recs.append({
                "action": "关注留存",
                "channel": ch,
                "reason": f"30日留存仅{worst_retention['retention_30d']:.1f}%，用户质量偏低",
                "suggestion": "优化获客人群定向，提升进入用户的匹配度；增加新用户引导流程",
            })

    return recs


def build_html(data, recs):
    attr = data["attribution"]
    roi = data["roi"]
    retention = data["retention"]
    images = data["images"]

    total_spend = roi["total_spend"].sum()
    total_conversions = roi["attributed_conversions"].sum()
    avg_cac = total_spend / total_conversions
    total_ltv = roi["total_ltv"].sum()

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>多渠道投放归因分析报告</title>
<style>
body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; max-width: 1100px; margin: 0 auto; padding: 40px 20px; background: #f8f9fa; color: #2c3e50; line-height: 1.6; }}
h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 12px; }}
h2 {{ color: #34495e; margin-top: 40px; padding: 8px 0; border-left: 4px solid #3498db; padding-left: 12px; }}
.summary-cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 24px 0; }}
.card {{ background: white; border-radius: 8px; padding: 20px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
.card .value {{ font-size: 28px; font-weight: bold; color: #3498db; }}
.card .label {{ font-size: 14px; color: #7f8c8d; margin-top: 4px; }}
table {{ width: 100%; border-collapse: collapse; margin: 16px 0; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
th {{ background: #3498db; color: white; padding: 12px 16px; text-align: left; font-weight: 600; }}
td {{ padding: 10px 16px; border-bottom: 1px solid #ecf0f1; }}
tr:hover td {{ background: #f7f9fc; }}
.img-container {{ text-align: center; margin: 20px 0; }}
.img-container img {{ max-width: 100%; border-radius: 8px; box-shadow: 0 2px 12px rgba(0,0,0,0.1); }}
.rec {{ background: white; border-radius: 8px; padding: 20px; margin: 12px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 4px solid #3498db; }}
.rec.scale {{ border-left-color: #2ecc71; }}
.rec.maintain {{ border-left-color: #3498db; }}
.rec.cut {{ border-left-color: #e74c3c; }}
.rec.watch {{ border-left-color: #f39c12; }}
.rec h3 {{ margin: 0 0 8px 0; }}
.tag {{ display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 12px; font-weight: bold; color: white; margin-right: 8px; }}
.tag.scale {{ background: #2ecc71; }}
.tag.maintain {{ background: #3498db; }}
.tag.cut {{ background: #e74c3c; }}
.tag.watch {{ background: #f39c12; }}
.footer {{ text-align: center; color: #95a5a6; margin-top: 60px; padding-top: 20px; border-top: 1px solid #ecf0f1; font-size: 13px; }}
</style>
</head>
<body>

<h1>多渠道投放归因分析报告</h1>
<p>分析周期: 2024年7月 - 2024年9月 | 渠道数: 5 | 用户样本: 10,000</p>

<h2>一、数据概览</h2>
<div class="summary-cards">
  <div class="card"><div class="value">{total_spend:,.0f}</div><div class="label">总投放花费(元)</div></div>
  <div class="card"><div class="value">{total_conversions:,.0f}</div><div class="label">归因转化数</div></div>
  <div class="card"><div class="value">{avg_cac:,.0f}</div><div class="label">平均CAC(元)</div></div>
  <div class="card"><div class="value">{total_ltv:,.0f}</div><div class="label">总LTV(元)</div></div>
</div>

<h2>二、归因模型对比</h2>
<p>同一个转化，不同归因模型会把功劳分配给不同渠道。以下对比四种归因模型的差异:</p>

<table>
<tr><th>渠道</th><th>首次触达</th><th>末次触达</th><th>线性归因</th><th>时间衰减</th></tr>
"""

    for _, row in attr.iterrows():
        html += f"<tr><td>{row['channel']}</td><td>{row['first_touch']:.1f}</td><td>{row['last_touch']:.1f}</td>"
        html += f"<td>{row['linear']:.1f}</td><td>{row['time_decay']:.1f}</td></tr>\n"

    html += "</table>\n"

    if "attribution_comparison" in images:
        html += f'<div class="img-container"><img src="data:image/png;base64,{images["attribution_comparison"]}" alt="归因对比"></div>\n'

    if "attribution_heatmap" in images:
        html += f'<div class="img-container"><img src="data:image/png;base64,{images["attribution_heatmap"]}" alt="归因热力图"></div>\n'

    html += """
<p><b>解读:</b> 信息流在首次触达归因下贡献最高(用户认知入口)，SEM在末次触达下贡献最高(转化收割)。
线性归因和时间衰减归因给出了更均衡的评估。后续ROI计算采用线性归因，避免对单一触点的过度/低估。</p>

<h2>三、渠道ROI分析</h2>
<table>
<tr><th>渠道</th><th>总花费</th><th>归因转化</th><th>CAC</th><th>平均LTV</th><th>LTV/CAC</th><th>ROI</th></tr>
"""

    for _, row in roi.iterrows():
        ltv_cac = row["ltv_cac_ratio"]
        color = "#2ecc71" if ltv_cac >= 3 else ("#f39c12" if ltv_cac >= 1 else "#e74c3c")
        html += f"<tr><td>{row['channel']}</td><td>{row['total_spend']:,.0f}</td>"
        html += f"<td>{row['attributed_conversions']:.0f}</td><td>{row['cac']:.0f}</td>"
        html += f"<td>{row['avg_ltv']:.0f}</td>"
        html += f'<td style="color:{color};font-weight:bold">{ltv_cac:.1f}x</td>'
        html += f"<td>{row['roi_pct']:.0f}%</td></tr>\n"

    html += "</table>\n"

    if "roi_comparison" in images:
        html += f'<div class="img-container"><img src="data:image/png;base64,{images["roi_comparison"]}" alt="ROI对比"></div>\n'

    if "spend_vs_roi" in images:
        html += f'<div class="img-container"><img src="data:image/png;base64,{images["spend_vs_roi"]}" alt="花费vs ROI"></div>\n'

    html += """
<h2>四、留存分析</h2>
<table>
<tr><th>渠道</th><th>转化用户数</th><th>7日留存</th><th>14日留存</th><th>30日留存</th></tr>
"""

    for _, row in retention.iterrows():
        ret30 = row["retention_30d"]
        color = "#2ecc71" if ret30 >= 35 else ("#f39c12" if ret30 >= 20 else "#e74c3c")
        html += f"<tr><td>{row['last_channel']}</td><td>{row['n_users']}</td>"
        html += f"<td>{row['retention_7d']:.1f}%</td><td>{row['retention_14d']:.1f}%</td>"
        html += f'<td style="color:{color};font-weight:bold">{ret30:.1f}%</td></tr>\n'

    html += "</table>\n"

    if "retention_curves" in images:
        html += f'<div class="img-container"><img src="data:image/png;base64,{images["retention_curves"]}" alt="留存曲线"></div>\n'

    html += "<h2>五、投放优化建议</h2>\n"

    action_map = {"加大投入": ("scale", "scale"), "保持投入": ("maintain", "maintain"),
                  "优化或缩减": ("cut", "cut"), "关注留存": ("watch", "watch")}
    for rec in recs:
        cls, tag_cls = action_map.get(rec["action"], ("maintain", "maintain"))
        html += f"""<div class="rec {cls}">
<h3><span class="tag {tag_cls}">{rec['action']}</span>{rec['channel']}</h3>
<p><b>原因:</b> {rec['reason']}</p>
<p><b>建议:</b> {rec['suggestion']}</p>
</div>\n"""

    html += """
<div class="footer">
<p>本报告基于模拟数据生成，用于展示多渠道归因分析方法论。</p>
<p>归因模型: 首次触达 / 末次触达 / 线性归因 / 时间衰减归因</p>
</div>
</body></html>"""

    return html


def main():
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")

    print("加载分析数据...")
    data = load_all_data(output_dir)

    print("生成投放建议...")
    recs = generate_recommendations(data)

    print("构建HTML报告...")
    html = build_html(data, recs)

    report_path = os.path.join(output_dir, "attribution_report.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n报告生成完成: {report_path}")
    print(f"报告大小: {os.path.getsize(report_path) / 1024:.0f} KB")

    print(f"\n投放建议摘要:")
    for rec in recs:
        print(f"  [{rec['action']}] {rec['channel']}: {rec['suggestion']}")


if __name__ == "__main__":
    main()
