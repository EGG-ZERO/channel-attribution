const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

// ============================================================
// Color palette: Teal Trust
// ============================================================
const C = {
  navy: "21295C",
  teal: "028090",
  seafoam: "00A896",
  mint: "02C39A",
  white: "FFFFFF",
  offWhite: "F5F7FA",
  lightGray: "E8ECF1",
  midGray: "8896A6",
  darkText: "1E293B",
  bodyText: "475569",
  accent: "028090",
  green: "059669",
  red: "DC2626",
  orange: "D97706",
  purple: "7C3AED",
  blue: "3498db",
};

const BASE = path.resolve(__dirname, "..");
const OUTPUT = path.join(BASE, "output");
const IMG = (name) => path.join(OUTPUT, name);

function renderIconSvg(IconComponent, color, size) {
  return ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
}

async function iconToBase64Png(IconComponent, color, size = 256) {
  const svg = renderIconSvg(IconComponent, color, size);
  const pngBuffer = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + pngBuffer.toString("base64");
}

const cardShadow = () => ({
  type: "outer", color: "000000", blur: 8, offset: 2, angle: 135, opacity: 0.1,
});

async function main() {
  const {
    FaBullhorn, FaSearch, FaUsers, FaChartBar, FaChartLine,
    FaArrowRight, FaCheckCircle, FaSeedling, FaShareAlt,
    FaMoneyBillWave, FaUserClock, FaBalanceScale,
    FaLightbulb, FaCrosshairs,
  } = require("react-icons/fa");

  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.author = "Data Analyst";
  pres.title = "多渠道投放归因分析报告";

  // Preload icons
  const icons = {};
  const iconList = [
    ["bullhorn", FaBullhorn, C.white],
    ["search", FaSearch, C.white],
    ["users", FaUsers, C.white],
    ["chartBar", FaChartBar, C.white],
    ["chartLine", FaChartLine, C.white],
    ["arrow", FaArrowRight, C.white],
    ["check", FaCheckCircle, C.white],
    ["seedling", FaSeedling, C.white],
    ["share", FaShareAlt, C.white],
    ["money", FaMoneyBillWave, C.white],
    ["userClock", FaUserClock, C.white],
    ["balance", FaBalanceScale, C.white],
    ["lightbulb", FaLightbulb, C.white],
    ["crosshairs", FaCrosshairs, C.white],
    ["searchAccent", FaSearch, "#" + C.teal],
    ["bullhornAccent", FaBullhorn, "#" + C.teal],
    ["usersAccent", FaUsers, "#" + C.teal],
    ["moneyAccent", FaMoneyBillWave, "#" + C.teal],
  ];
  for (const [key, Comp, color] of iconList) {
    icons[key] = await iconToBase64Png(Comp, color);
  }

  // ========================================
  // SLIDE 1: Cover
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.navy };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.6, w: 10, h: 1.025, fill: { color: C.teal },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.5, w: 10, h: 0.06, fill: { color: C.mint },
    });
    s.addText("多渠道投放\n归因分析报告", {
      x: 0.8, y: 1.0, w: 8.4, h: 2.4,
      fontSize: 40, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, lineSpacingMultiple: 1.3, margin: 0,
    });
    s.addText("5渠道归因模型对比与ROI优化策略", {
      x: 0.8, y: 3.3, w: 8, h: 0.5,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.mint, margin: 0,
    });
    s.addText("数据分析项目作品集", {
      x: 0.8, y: 4.75, w: 4, h: 0.4,
      fontSize: 12, fontFace: "Microsoft YaHei", color: C.white, margin: 0,
    });
    s.addText("2024年Q3投放数据", {
      x: 5.2, y: 4.75, w: 4, h: 0.4,
      fontSize: 12, fontFace: "Microsoft YaHei", color: C.white,
      align: "right", margin: 0,
    });
  }

  // ========================================
  // SLIDE 2: Project Background
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("项目背景与目标", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    s.addText("核心问题", {
      x: 0.8, y: 1.2, w: 4, h: 0.4,
      fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });
    s.addText([
      { text: "5个渠道同时投放，总预算21万/月，但不知道：", options: { breakLine: true, fontSize: 13, color: C.bodyText } },
      { text: "哪个渠道真正带来了转化？该砍谁、加谁？", options: { breakLine: true, fontSize: 13, color: C.red, bold: true } },
      { text: "用户转化前经历多个触点，单一渠道归因不准确。", options: { fontSize: 13, color: C.bodyText } },
    ], { x: 0.8, y: 1.65, w: 4.2, h: 1.0, fontFace: "Microsoft YaHei", margin: 0 });

    // Channel overview cards
    const channels = [
      { name: "SEM", budget: "8万/月", trait: "高意图收割", color: C.blue },
      { name: "信息流", budget: "6万/月", trait: "大曝光引流", color: C.red },
      { name: "KOL", budget: "4万/月", trait: "中转化延迟", color: C.green },
      { name: "SEO", budget: "1万/月", trait: "低成本长尾", color: C.orange },
      { name: "社群裂变", budget: "2万/月", trait: "社交传播", color: C.purple },
    ];
    channels.forEach((ch, i) => {
      const x = 0.5 + i * 1.85;
      const y = 3.0;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 1.7, h: 1.5, fill: { color: C.white },
        shadow: cardShadow(),
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: 1.7, h: 0.06, fill: { color: ch.color },
      });
      s.addText(ch.name, {
        x, y: y + 0.2, w: 1.7, h: 0.35,
        fontSize: 14, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, align: "center", margin: 0,
      });
      s.addText(ch.budget, {
        x, y: y + 0.55, w: 1.7, h: 0.3,
        fontSize: 18, fontFace: "Microsoft YaHei", color: ch.color,
        bold: true, align: "center", margin: 0,
      });
      s.addText(ch.trait, {
        x, y: y + 0.9, w: 1.7, h: 0.3,
        fontSize: 10, fontFace: "Microsoft YaHei", color: C.midGray,
        align: "center", margin: 0,
      });
    });

    // Key metrics
    const metrics = [
      { label: "用户量", value: "10,000" },
      { label: "触点记录", value: "36,000+" },
      { label: "转化用户", value: "4,095" },
      { label: "时间跨度", value: "3个月" },
    ];
    metrics.forEach((m, i) => {
      const x = 5.5 + (i % 2) * 2.1;
      const y = 1.2 + Math.floor(i / 2) * 0.8;
      s.addText(m.value, {
        x, y, w: 1.9, h: 0.35,
        fontSize: 18, fontFace: "Microsoft YaHei", color: C.teal,
        bold: true, margin: 0,
      });
      s.addText(m.label, {
        x, y: y + 0.35, w: 1.9, h: 0.25,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.midGray,
        margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 3: Attribution Models
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("四种归因模型对比", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    const models = [
      { name: "首次触达", desc: "转化归功于用户\n第一次接触的渠道", bias: "偏向引流渠道", color: C.blue },
      { name: "末次触达", desc: "转化归功于转化前\n最后接触的渠道", bias: "偏向收割渠道", color: C.red },
      { name: "线性归因", desc: "转化均匀分配给\n路径上所有渠道", bias: "最均衡公正", color: C.green },
      { name: "时间衰减", desc: "越靠近转化的\n触点权重越高", bias: "介于线性和末次", color: C.orange },
    ];
    models.forEach((m, i) => {
      const x = 0.5 + i * 2.35;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.15, w: 2.15, h: 2.0, fill: { color: C.white },
        shadow: cardShadow(),
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.15, w: 2.15, h: 0.06, fill: { color: m.color },
      });
      s.addText(m.name, {
        x: x + 0.1, y: 1.35, w: 1.95, h: 0.35,
        fontSize: 15, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, align: "center", margin: 0,
      });
      s.addText(m.desc, {
        x: x + 0.1, y: 1.75, w: 1.95, h: 0.6,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.bodyText,
        align: "center", margin: 0,
      });
      s.addText(m.bias, {
        x: x + 0.1, y: 2.5, w: 1.95, h: 0.3,
        fontSize: 10, fontFace: "Microsoft YaHei", color: m.color,
        bold: true, align: "center", margin: 0,
      });
    });

    // Attribution comparison chart
    if (fs.existsSync(IMG("attribution_comparison.png"))) {
      s.addImage({
        path: IMG("attribution_comparison.png"),
        x: 0.3, y: 3.3, w: 9.4, h: 2.1,
        sizing: { type: "contain", w: 9.4, h: 2.1 },
      });
    }
  }

  // ========================================
  // SLIDE 4: Attribution Heatmap
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("归因结果差异分析", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // Heatmap
    if (fs.existsSync(IMG("attribution_heatmap.png"))) {
      s.addImage({
        path: IMG("attribution_heatmap.png"),
        x: 0.3, y: 1.0, w: 5.2, h: 4.3,
        sizing: { type: "contain", w: 5.2, h: 4.3 },
      });
    }

    // Key insights
    s.addText("关键发现", {
      x: 5.8, y: 1.2, w: 3.5, h: 0.35,
      fontSize: 15, fontFace: "Microsoft YaHei", color: C.darkText,
      bold: true, margin: 0,
    });

    const insights = [
      { title: "信息流被末次归因严重低估", desc: "首次触达1,446 vs 末次触达651，差距2.2倍。信息流主要在路径前端引流，不在最后收割", color: C.red },
      { title: "SEM被首次归因低估", desc: "首次触达753 vs 末次触达1,598，SEM是典型的转化收割渠道，出现在路径末端", color: C.blue },
      { title: "SEO在所有模型下都稳定", desc: "各模型间差异小，说明SEO同时出现在路径前端和末端，角色均衡", color: C.green },
    ];
    insights.forEach((ins, i) => {
      const y = 1.7 + i * 1.2;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 5.8, y, w: 0.06, h: 0.9, fill: { color: ins.color },
      });
      s.addText(ins.title, {
        x: 6.05, y, w: 3.5, h: 0.3,
        fontSize: 11, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, margin: 0,
      });
      s.addText(ins.desc, {
        x: 6.05, y: y + 0.3, w: 3.5, h: 0.6,
        fontSize: 10, fontFace: "Microsoft YaHei", color: C.bodyText,
        margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 5: Channel ROI
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("渠道ROI分析", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    // ROI comparison chart
    if (fs.existsSync(IMG("roi_comparison.png"))) {
      s.addImage({
        path: IMG("roi_comparison.png"),
        x: 0.2, y: 1.0, w: 9.6, h: 4.3,
        sizing: { type: "contain", w: 9.6, h: 4.3 },
      });
    }
  }

  // ========================================
  // SLIDE 6: Spend vs ROI Bubble
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("渠道效率矩阵", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    if (fs.existsSync(IMG("spend_vs_roi.png"))) {
      s.addImage({
        path: IMG("spend_vs_roi.png"),
        x: 0.3, y: 1.0, w: 5.5, h: 4.3,
        sizing: { type: "contain", w: 5.5, h: 4.3 },
      });
    }

    // Channel ROI summary table
    const headerOpts = { fill: { color: C.navy }, color: C.white, bold: true, fontSize: 9, fontFace: "Microsoft YaHei", align: "center", valign: "middle" };
    const cellOpts = { fontSize: 9, fontFace: "Microsoft YaHei", align: "center", valign: "middle", color: C.darkText };

    const tableRows = [
      [
        { text: "渠道", options: headerOpts },
        { text: "CAC", options: headerOpts },
        { text: "LTV/CAC", options: headerOpts },
        { text: "ROI", options: headerOpts },
      ],
    ];
    const roiData = [
      { ch: "SEO", cac: "48", ltv: "15.1x", roi: "1,091%", color: C.green },
      { ch: "SEM", cac: "218", ltv: "3.1x", roi: "388%", color: C.blue },
      { ch: "社群裂变", cac: "90", ltv: "3.9x", roi: "308%", color: C.purple },
      { ch: "KOL", cac: "154", ltv: "3.6x", roi: "252%", color: C.teal },
      { ch: "信息流", cac: "158", ltv: "2.7x", roi: "55%", color: C.red },
    ];
    roiData.forEach((r, i) => {
      const rowFill = i % 2 === 0 ? C.white : C.lightGray;
      const opts = { ...cellOpts, fill: { color: rowFill } };
      tableRows.push([
        { text: r.ch, options: { ...opts, bold: true, color: r.color } },
        { text: r.cac + "元", options: opts },
        { text: r.ltv, options: { ...opts, bold: true, color: parseFloat(r.ltv) >= 3 ? C.green : C.red } },
        { text: r.roi, options: opts },
      ]);
    });

    s.addTable(tableRows, {
      x: 6.0, y: 1.2, w: 3.7,
      colW: [0.85, 0.75, 0.85, 0.85],
      border: { pt: 0.5, color: C.lightGray },
      rowH: [0.35, 0.35, 0.35, 0.35, 0.35, 0.35],
    });

    s.addText("LTV/CAC > 3x为健康线", {
      x: 6.0, y: 3.5, w: 3.7, h: 0.3,
      fontSize: 10, fontFace: "Microsoft YaHei", color: C.midGray,
      align: "center", margin: 0,
    });
  }

  // ========================================
  // SLIDE 7: Retention
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("渠道用户留存分析", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    if (fs.existsSync(IMG("retention_curves.png"))) {
      s.addImage({
        path: IMG("retention_curves.png"),
        x: 0.3, y: 1.0, w: 5.5, h: 4.3,
        sizing: { type: "contain", w: 5.5, h: 4.3 },
      });
    }

    // Retention table
    const headerOpts = { fill: { color: C.navy }, color: C.white, bold: true, fontSize: 10, fontFace: "Microsoft YaHei", align: "center", valign: "middle" };
    const cellOpts = { fontSize: 10, fontFace: "Microsoft YaHei", align: "center", valign: "middle", color: C.darkText };

    const retRows = [
      [
        { text: "渠道", options: headerOpts },
        { text: "7日留存", options: headerOpts },
        { text: "30日留存", options: headerOpts },
      ],
    ];
    const retData = [
      { ch: "SEO", d7: "59.8%", d30: "44.2%", color: C.green },
      { ch: "SEM", d7: "54.3%", d30: "34.1%", color: C.blue },
      { ch: "KOL", d7: "48.8%", d30: "28.6%", color: C.teal },
      { ch: "信息流", d7: "41.5%", d30: "22.0%", color: C.red },
      { ch: "社群裂变", d7: "36.3%", d30: "16.3%", color: C.purple },
    ];
    retData.forEach((r, i) => {
      const rowFill = i % 2 === 0 ? C.white : C.lightGray;
      const opts = { ...cellOpts, fill: { color: rowFill } };
      retRows.push([
        { text: r.ch, options: { ...opts, bold: true, color: r.color } },
        { text: r.d7, options: opts },
        { text: r.d30, options: opts },
      ]);
    });

    s.addTable(retRows, {
      x: 6.0, y: 1.2, w: 3.5,
      colW: [1.1, 1.1, 1.1],
      border: { pt: 0.5, color: C.lightGray },
      rowH: [0.38, 0.38, 0.38, 0.38, 0.38, 0.38],
    });

    s.addText("SEO用户质量最高：30日留存44.2%，远超其他渠道", {
      x: 6.0, y: 3.7, w: 3.5, h: 0.5,
      fontSize: 11, fontFace: "Microsoft YaHei", color: C.green,
      bold: true, margin: 0,
    });
  }

  // ========================================
  // SLIDE 8: Optimization Recommendations
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.offWhite };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.navy },
    });
    s.addText("投放优化建议", {
      x: 0.8, y: 0.15, w: 8, h: 0.6,
      fontSize: 22, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    const recs = [
      {
        icon: "seedling", action: "加大", channel: "SEO",
        reason: "CAC最低(48元)，LTV/CAC高达15.1x，30日留存44.2%。用户主动搜索而来，质量最高",
        suggestion: "增加内容投入和技术SEO预算，从1万/月提至3万/月", color: C.green,
      },
      {
        icon: "search", action: "维持", channel: "SEM",
        reason: "转化收割能力强，LTV/CAC 3.1x过健康线。但CAC偏高(218元)，需控制出价",
        suggestion: "保持8万/月预算，优化关键词出价，降低无效点击", color: C.blue,
      },
      {
        icon: "share", action: "优化", channel: "社群裂变",
        reason: "CAC不高(90元)，LTV/CAC 3.9x。但30日留存仅16.3%，用户质量参差",
        suggestion: "提高裂变门槛，筛选高质量种子用户，预算维持2万/月", color: C.purple,
      },
      {
        icon: "bullhorn", action: "缩减", channel: "信息流",
        reason: "LTV/CAC仅2.7x(低于健康线)，ROI 55%，30日留存22%。大曝光但转化效率低",
        suggestion: "预算从6万/月缩至3万/月，省下的3万转投SEO", color: C.red,
      },
    ];
    recs.forEach((r, i) => {
      const y = 1.15 + i * 1.05;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.6, y, w: 8.8, h: 0.9, fill: { color: C.white },
        shadow: cardShadow(),
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.6, y, w: 0.06, h: 0.9, fill: { color: r.color },
      });

      // Action badge
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.85, y: y + 0.15, w: 0.7, h: 0.28, fill: { color: r.color },
      });
      s.addText(r.action, {
        x: 0.85, y: y + 0.15, w: 0.7, h: 0.28,
        fontSize: 10, fontFace: "Microsoft YaHei", color: C.white,
        bold: true, align: "center", valign: "middle", margin: 0,
      });

      s.addText(r.channel, {
        x: 1.7, y: y + 0.1, w: 1.2, h: 0.35,
        fontSize: 16, fontFace: "Microsoft YaHei", color: C.darkText,
        bold: true, margin: 0, valign: "middle",
      });
      s.addText(r.reason, {
        x: 2.9, y: y + 0.08, w: 4.0, h: 0.35,
        fontSize: 10, fontFace: "Microsoft YaHei", color: C.bodyText,
        margin: 0, valign: "middle",
      });
      s.addText(r.suggestion, {
        x: 2.9, y: y + 0.48, w: 6.3, h: 0.3,
        fontSize: 10, fontFace: "Microsoft YaHei", color: r.color,
        bold: true, margin: 0,
      });
    });
  }

  // ========================================
  // SLIDE 9: Summary
  // ========================================
  {
    const s = pres.addSlide();
    s.background = { color: C.navy };
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.6, w: 10, h: 1.025, fill: { color: C.teal },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 4.5, w: 10, h: 0.06, fill: { color: C.mint },
    });

    s.addText("总结与关键结论", {
      x: 0.8, y: 0.4, w: 8, h: 0.6,
      fontSize: 28, fontFace: "Microsoft YaHei", color: C.white,
      bold: true, margin: 0,
    });

    const conclusions = [
      { num: "01", title: "单一归因模型有系统性偏差", desc: "首次归因高估信息流2.2倍，末次归因高估SEM 2.1倍，线性归因最均衡" },
      { num: "02", title: "SEO是最被低估的渠道", desc: "CAC 48元(最低)，LTV/CAC 15.1x(最高)，30日留存44.2%(最高)" },
      { num: "03", title: "信息流ROI最差", desc: "LTV/CAC仅2.7x，低于3x健康线，建议缩减50%预算转投SEO" },
      { num: "04", title: "多触点用户转化率更高", desc: "多渠道触达用户转化率50.4%，远超单触点28.1%，渠道协同效应显著" },
    ];
    conclusions.forEach((c, i) => {
      const y = 1.3 + i * 0.75;
      s.addText(c.num, {
        x: 0.8, y, w: 0.6, h: 0.5,
        fontSize: 22, fontFace: "Microsoft YaHei", color: C.mint,
        bold: true, margin: 0,
      });
      s.addText(c.title, {
        x: 1.5, y, w: 3, h: 0.3,
        fontSize: 15, fontFace: "Microsoft YaHei", color: C.white,
        bold: true, margin: 0,
      });
      s.addText(c.desc, {
        x: 1.5, y: y + 0.3, w: 7.5, h: 0.35,
        fontSize: 12, fontFace: "Microsoft YaHei", color: C.mint, margin: 0,
      });
    });

    s.addText("技术栈: Python  |  Pandas  |  Scipy  |  Matplotlib  |  SQLite  |  Jinja2", {
      x: 0.8, y: 4.75, w: 8.4, h: 0.35,
      fontSize: 11, fontFace: "Microsoft YaHei", color: C.white,
      align: "center", margin: 0,
    });
  }

  // ========================================
  // Save
  // ========================================
  const outputPath = path.join(OUTPUT, "多渠道投放归因分析报告.pptx");
  await pres.writeFile({ fileName: outputPath });
  console.log("PPT saved to: " + outputPath);
}

main().catch(console.error);
