# 多渠道投放归因分析

## 做什么

模拟多渠道用户获取数据，实现首次触达/末次触达/线性/时间衰减四种归因模型，计算各渠道CAC和LTV/CAC，演示归因口径的选择如何改变预算分配结论。

定位为营销分析方法演示：数据由脚本按行业参考参数生成，报告中的投放建议是方法演示的产物，不构成真实业务结论。

## 怎么跑

```bash
# 安装依赖
pip install -r requirements.txt

# 1. 生成模拟数据
python src/generate_data.py

# 2. 归因分析
python src/attribution.py

# 3. ROI和留存分析
python src/roi_analysis.py

# 4. 生成分析报告
python src/report.py
```

## 目录结构

```
├── data/
│   ├── touchpoints.csv      # 用户触点数据
│   ├── conversions.csv      # 转化数据
│   └── channel_spend.csv    # 渠道花费数据
├── notebooks/
│   └── exploration.ipynb    # 探索性分析
├── src/
│   ├── generate_data.py     # 生成模拟数据
│   ├── attribution.py       # 三种归因模型实现
│   ├── roi_analysis.py      # CAC/LTV/留存计算
│   └── report.py            # 生成分析报告和图表
├── output/                  # 图表和分析报告
├── requirements.txt
└── README.md
```

## 数据说明

数据为Python脚本生成的模拟数据，模拟5个渠道（搜索广告、信息流、KOL合作、自然搜索、社群裂变）的用户获取场景。模拟逻辑参考真实投放数据的分布特征。

## 依赖

- Python 3.10+
- pandas, numpy
- matplotlib, seaborn, plotly
- scipy

## 备注

作品集项目，面试时重点讲：三种归因模型的差异和适用场景、为什么不同归因下同一渠道的贡献值不同、最终投放建议背后的数据逻辑。
