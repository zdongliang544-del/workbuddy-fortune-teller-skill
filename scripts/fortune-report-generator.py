#!/usr/bin/env python3
"""
fortune-report-generator.py
生成命理分析报告 HTML，可转为 PDF

用法：
  python3 fortune-report-generator.py --name "张芮宁" --gender "女" \
    --solar "2026年6月9日" --time "12:42" --city "杭州" \
    --bazi "丙午,甲午,甲寅,庚午" --day_master "甲木" \
    --wuxing "木:偏旺,火:极旺,金:弱,土:弱,水:缺" \
    --conclusion "聪明口才好,独立有主见,五行需补水,婚姻宜晚" \
    --ziiwei "命宫:亥-紫微天府,身宫:巳-紫微,五行局:水二局,化忌:廉贞在子女宫" \
    --name_tips "小名补水,穿戴黑色,床头朝北" \
    --dayun "0-10岁:癸巳-癸水透干-补水幼年期,10-20岁:壬辰-壬辰水库-学业运佳,40-50岁:己丑-土克水-需注意身体"

输出：
  {name}-fortune-report.html（同目录）
"""

import argparse
import sys
import os

def build_html(args):
    name = args.name or "未知"
    gender = args.gender or "未知"
    solar = args.solar or ""
    lunar = args.lunar or ""
    time_ = args.time or ""
    city = args.city or ""
    bazi = (args.bazi or "").split(",")
    day_master = args.day_master or ""
    wuxing = args.wuxing or ""
    conclusion = (args.conclusion or "").split(",")
    ziiwei = args.ziiwei or ""
    name_tips = args.name_tips or ""
    dayun = (args.dayun or "").split(",")
    output_path = args.output or f"{name}-fortune-report.html"

    # 解析八字四柱
    pillars = ["年柱", "月柱", "日柱", "时柱"]
    bazi_rows = ""
    for i, p in enumerate(bazi[:4]):
        bazi_rows += f"<tr><td><strong>{pillars[i]}</strong></td><td>{p}</td></tr>\n"

    # 解析五行
    wuxing_rows = ""
    for item in wuxing.split(","):
        if ":" in item:
            k, v = item.split(":", 1)
            color = "#e74c3c" if "缺" in v or "极旺" in v else "#27ae60" if "旺" in v else "#999"
            wuxing_rows += f"<tr><td>{k}</td><td style='color:{color}'>{v}</td></tr>\n"

    # 解析结论标签
    conclusion_tags = ""
    tag_colors = {"聪明": "tag-blue", "口才好": "tag-blue", "独立": "tag-orange",
                  "需补水": "tag-red", "缺水": "tag-red", "婚姻宜晚": "tag-orange",
                  "聪明好学": "tag-green", "表达能力强": "tag-blue"}
    for c in conclusion:
        c = c.strip()
        cls = tag_colors.get(c, "tag-blue")
        conclusion_tags += f'<span class="tag {cls}">{c}</span>\n'

    # 解析大运
    dayun_rows = ""
    for item in dayun:
        if ":" in item:
            period, rest = item.split(":", 1)
            parts = rest.split("-")
            age = period
            yun = parts[0] if len(parts) > 0 else ""
            desc = parts[-1] if len(parts) > 1 else ""
            bg = "background:#e8f8ef" if "水" in yun or "补水" in desc else ("background:#fef5f5" if "土克" in desc or "忌" in desc else "")
            dayun_rows += f"<tr style='{bg}'><td>{age}</td><td>{yun}</td><td>{desc}</td></tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} · 命理分析报告</title>
<style>
  * {{ margin:0; padding:0; box-sizing: border-box; }}
  body {{
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: #f5f0eb;
    color: #2c2c2c;
    line-height: 1.8;
  }}
  .hero {{
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: #fff;
    padding: 48px 40px 40px;
    border-bottom: 4px solid #e8a87c;
  }}
  .hero h1 {{ font-size: 28px; font-weight: 700; letter-spacing: 2px; }}
  .hero .meta {{ margin-top: 16px; font-size: 14px; color: #b0b8c8; line-height: 2; }}
  .hero .meta span {{ display: inline-block; background: rgba(255,255,255,0.1); padding: 2px 12px; border-radius: 4px; margin-right: 8px; }}
  .container {{ max-width: 800px; margin: 0 auto; padding: 0 24px 60px; }}
  .section {{
    background: #fff;
    border-radius: 12px;
    margin-top: 28px;
    padding: 32px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  }}
  .section-title {{
    font-size: 18px;
    font-weight: 700;
    color: #1a1a2e;
    border-left: 4px solid #e8a87c;
    padding-left: 12px;
    margin-bottom: 20px;
  }}
  .tag-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }}
  .tag {{
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
  }}
  .tag-red {{ background: #fde8e8; color: #c0392b; }}
  .tag-blue {{ background: #e8f0fe; color: #1a5276; }}
  .tag-green {{ background: #e8f8ef; color: #1e8449; }}
  .tag-orange {{ background: #fef3e8; color: #9c640c; }}
  table {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 14px; }}
  th {{ background: #f8f4f0; color: #555; font-weight: 600; padding: 10px 14px; text-align: left; border-bottom: 2px solid #e8a87c; }}
  td {{ padding: 10px 14px; border-bottom: 1px solid #f0ebe5; }}
  .highlight-box {{
    background: #fdf8f0;
    border-left: 4px solid #e8a87c;
    padding: 16px 20px;
    border-radius: 0 8px 8px 0;
    margin: 16px 0;
    font-size: 14px;
    line-height: 1.9;
  }}
  .warn-box {{
    background: #fef5f5;
    border-left: 4px solid #e74c3c;
    padding: 16px 20px;
    border-radius: 0 8px 8px 0;
    margin: 16px 0;
    font-size: 14px;
    line-height: 1.9;
  }}
  .footer {{
    text-align: center;
    padding: 32px 0 16px;
    font-size: 12px;
    color: #999;
    line-height: 1.8;
  }}
  @media print {{
    body {{ background: #fff; }}
    .section {{ box-shadow: none; }}
  }}
</style>
</head>
<body>

<div class="hero">
  <h1>{name} · 命理分析报告</h1>
  <div class="meta">
    <span>出生：{solar} {time_}</span>
    <span>{gender} · {city}</span>
    {f'<span>农历：{lunar}</span>' if lunar else ''}
  </div>
</div>

<div class="container">

  <div class="section">
    <div class="section-title">核心结论</div>
    <div class="tag-row">
      {conclusion_tags}
    </div>
  </div>

  <div class="section">
    <div class="section-title">八字排盘</div>
    <table>
      <tr><th>柱别</th><th>干支</th></tr>
      {bazi_rows}
    </table>
    <table>
      <tr><th>五行</th><th>状态</th></tr>
      {wuxing_rows}
    </table>
    {f'<div class="highlight-box">日主：<strong>{day_master}</strong></div>' if day_master else ''}
  </div>

  {f'''<div class="section">
    <div class="section-title">紫薇斗数要点</div>
    <div class="highlight-box">{ziiwei}</div>
  </div>''' if ziiwei else ''}

  {f'''<div class="section">
    <div class="section-title">名字补救建议</div>
    <div class="highlight-box">{name_tips}</div>
  </div>''' if name_tips else ''}

  {f'''<div class="section">
    <div class="section-title">大运走势</div>
    <table>
      <tr><th>年龄</th><th>大运</th><th>说明</th></tr>
      {dayun_rows}
    </table>
  </div>''' if dayun_rows else ''}

  <div class="section">
    <div class="section-title">⚠️ 重要说明</div>
    <div class="warn-box">
      1. 八字排盘为AI手算，日柱建议用万年历核对。<br>
      2. 紫薇斗数安星为AI手算，建议用「文墨天机」APP核对星曜落宫。<br>
      3. 命理分析仅供参考，个人的发展取决于教育、环境与自身努力。<br>
      4. 不同流派结论可能不同，取各流派共同认定部分最为可信。
    </div>
  </div>

  <div class="footer">
    排盘工具：AI多流派命理分析（子平/滴天髓/穷通宝鉴/神煞/盲派/紫薇斗数）<br>
    仅供参考，理性看待 ❤<br>
    生成时间：2026年
  </div>

</div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ HTML报告已生成：{output_path}")
    return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="命理分析报告HTML生成器")
    parser.add_argument("--name", required=True, help="姓名")
    parser.add_argument("--gender", default="", help="性别")
    parser.add_argument("--solar", default="", help="公历出生日期")
    parser.add_argument("--lunar", default="", help="农历出生日期")
    parser.add_argument("--time", default="", help="出生时间")
    parser.add_argument("--city", default="", help="出生城市")
    parser.add_argument("--bazi", default="", help="四柱，逗号分隔，如：丙午,甲午,甲寅,庚午")
    parser.add_argument("--day_master", default="", help="日主，如：甲木")
    parser.add_argument("--wuxing", default="", help="五行状态，逗号分隔，如：木:偏旺,火:极旺,水:缺")
    parser.add_argument("--conclusion", default="", help="核心结论标签，逗号分隔")
    parser.add_argument("--ziiwei", default="", help="紫薇斗数要点（纯文本）")
    parser.add_argument("--name_tips", default="", help="名字补救建议（纯文本）")
    parser.add_argument("--dayun", default="", help="大运，逗号分隔，格式：年龄:大运-说明")
    parser.add_argument("--output", default="", help="输出HTML路径")
    args = parser.parse_args()
    build_html(args)
