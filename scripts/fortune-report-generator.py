#!/usr/bin/env python3
"""
fortune-report-generator.py v2.0
命理分析报告 HTML 生成器，支持双模板 + iztro-py 精准紫薇数据
用法：
  python3 fortune-report-generator.py --name "张芮宁" --gender "女" ...
或由 Skill 直接 import 调用 build_html_v2()
"""
import argparse
import sys
import os
import json
from datetime import datetime

# ============ 模板 CSS ============

CSS_MODERN = """
  * { margin:0; padding:0; box-sizing: border-box; }
  body {
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: #f5f0eb;
    color: #2c2c2c;
    line-height: 1.8;
  }
  .hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: #fff;
    padding: 48px 40px 40px;
    border-bottom: 4px solid #e8a87c;
  }
  .hero h1 { font-size: 26px; font-weight: 700; letter-spacing: 2px; }
  .hero .meta { margin-top: 14px; font-size: 13px; color: #b0b8c8; line-height: 2.2; }
  .hero .meta span { display: inline-block; background: rgba(255,255,255,0.1); padding: 3px 12px; border-radius: 4px; margin-right: 8px; margin-bottom: 4px; }
  .container { max-width: 800px; margin: 0 auto; padding: 0 24px 60px; }
  .section {
    background: #fff;
    border-radius: 12px;
    margin-top: 28px;
    padding: 28px 32px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  }
  .section-title {
    font-size: 17px; font-weight: 700; color: #1a1a2e;
    border-left: 4px solid #e8a87c; padding-left: 12px; margin-bottom: 18px;
  }
  .tag-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
  .tag {
    display: inline-block; padding: 3px 14px; border-radius: 20px;
    font-size: 12px; font-weight: 600;
  }
  .tag-red { background: #fde8e8; color: #c0392b; }
  .tag-blue { background: #e8f0fe; color: #1a5276; }
  .tag-green { background: #e8f8ef; color: #1e8449; }
  .tag-orange { background: #fef3e8; color: #9c640c; }
  table { width:100%; border-collapse: collapse; margin: 14px 0; font-size: 14px; }
  th { background: #f8f4f0; color: #555; font-weight: 600; padding: 9px 14px; text-align: left; border-bottom: 2px solid #e8a87c; }
  td { padding: 9px 14px; border-bottom: 1px solid #f0ebe5; }
  .highlight-box {
    background: #fdf8f0; border-left: 4px solid #e8a87c;
    padding: 14px 20px; border-radius: 0 8px 8px 0; margin: 14px 0;
    font-size: 14px; line-height: 1.9;
  }
  .warn-box {
    background: #fef5f5; border-left: 4px solid #e74c3c;
    padding: 14px 20px; border-radius: 0 8px 8px 0; margin: 14px 0;
    font-size: 13px; line-height: 1.9; color: #c0392b;
  }
  .star-table td:nth-child(2) { font-size: 13px; }
  .dignity { font-size: 11px; padding: 1px 6px; border-radius: 3px; margin-left: 4px; }
  .d-miao { background: #c0392b; color: #fff; }
  .d-wang { background: #e8a87c; color: #1a1a2e; }
  .d-de { color: #666; }
  .d-ping { color: #999; }
  .d-xian { color: #bbb; text-decoration: line-through; }
  .footer {
    text-align: center; padding: 28px 0 16px;
    font-size: 12px; color: #999; line-height: 1.8;
  }
  @media print { body { background: #fff; } .section { box-shadow: none; } }
  @media (max-width: 600px) {
    .hero { padding: 32px 20px 28px; }
    .hero h1 { font-size: 20px; }
    .container { padding: 0 12px 40px; }
    .section { padding: 20px; margin-top: 20px; }
  }
"""

CSS_ANCIENT = """
  * { margin:0; padding:0; box-sizing: border-box; }
  body {
    font-family: "KaiTi", "STKaiti", "Noto Serif SC", serif;
    background-color: #f5f0d8;
    background-image:
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)' opacity='0.07'/%3E%3C/svg%3E");
    background-size: 200px 200px;
    color: #1a1a1a;
    line-height: 2;
    min-height: 100vh;
  }
  .hero {
    background: #1a1a1a;
    color: #f5f0d8;
    padding: 48px 40px 36px;
    border-bottom: 3px solid #c41e1e;
    text-align: center;
  }
  .hero h1 { font-size: 28px; font-weight: 900; letter-spacing: 8px; }
  .hero .meta { margin-top: 14px; font-size: 13px; color: #aaa; line-height: 2.2; }
  .hero .meta span { border: 1px solid #555; padding: 2px 12px; margin: 0 4px; }
  .container { max-width: 800px; margin: 0 auto; padding: 0 32px 60px; }
  .section {
    background: rgba(255,255,255,0.5);
    border: 1px solid #d4c5a0;
    border-radius: 2px;
    margin-top: 28px;
    padding: 24px 28px;
    box-shadow: 2px 2px 8px rgba(0,0,0,0.06);
  }
  .section-title {
    font-size: 17px; font-weight: 700; color: #1a1a1a;
    border-left: 4px solid #c41e1e; padding-left: 14px; margin-bottom: 18px;
    letter-spacing: 2px;
  }
  .tag-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
  .tag {
    display: inline-block; padding: 3px 14px; border-radius: 2px;
    font-size: 12px; font-weight: 600;
    border: 1px solid #d4c5a0;
  }
  .tag-red { background: rgba(196,30,30,0.08); color: #c41e1e; border-color: #c41e1e; }
  .tag-blue { background: rgba(26,26,42,0.06); color: #1a1a2e; }
  .tag-green { background: rgba(39,174,96,0.08); color: #1e8449; }
  .tag-orange { background: rgba(232,168,124,0.15); color: #9c640c; }
  table { width:100%; border-collapse: collapse; margin: 14px 0; font-size: 14px; }
  th { background: #1a1a1a; color: #f5f0d8; padding: 8px 14px; font-weight: 700; letter-spacing: 1px; }
  td { border: 1px solid #d4c5a0; padding: 8px 14px; }
  tr:nth-child(even) td { background: rgba(255,255,255,0.4); }
  .highlight-box {
    background: rgba(255,255,255,0.6); border-left: 4px solid #1a1a1a;
    padding: 14px 20px; margin: 14px 0; font-size: 14px; line-height: 1.9;
  }
  .warn-box {
    border-left: 4px solid #c41e1e;
    background: rgba(196,30,30,0.05);
    padding: 14px 20px; margin: 14px 0;
    font-size: 13px; line-height: 1.9; color: #c41e1e;
  }
  .dignity { font-size: 11px; padding: 1px 6px; border-radius: 2px; margin-left: 4px; }
  .d-miao { background: #c41e1e; color: #fff; }
  .d-wang { background: #e8a87c; color: #1a1a1a; }
  .d-de { color: #666; }
  .d-ping { color: #999; }
  .d-xian { color: #bbb; text-decoration: line-through; }
  .seal {
    float: right; width: 56px; height: 56px; border: 2px solid #c41e1e;
    display: flex; align-items: center; justify-content: center;
    color: #c41e1e; font-size: 10px; transform: rotate(-15deg); opacity: 0.4;
    margin: -10px -10px 10px 10px;
  }
  .footer { text-align: center; padding: 28px 0 16px; font-size: 12px; color: #999; line-height: 1.8; }
  @media print { body { background: #fff; } .section { box-shadow: none; background: #fff; } }
  @media (max-width: 600px) {
    .hero { padding: 32px 16px 28px; }
    .hero h1 { font-size: 20px; letter-spacing: 4px; }
    .container { padding: 0 12px 40px; }
    .section { padding: 16px; margin-top: 20px; }
  }
"""


# ============ 核心函数 ============

def star_html(star_list, highlight_stem=None):
    """将星曜列表转为HTML（含庙陷标签）"""
    if not star_list:
        return '<span style="color:#bbb">无主星</span>'
    html = ""
    for s in star_list:
        name = s.get('name', '')
        d = s.get('brightness', '')
        cls = {'庙':'d-miao','旺':'d-wang','得':'d-de','平':'d-ping','利':'d-wang','陷':'d-xian','落':'d-xian'}.get(d, 'd-ping')
        mark = f' <span class="dignity {cls}">{d}</span>' if d else ''
        # 用神高亮
        if highlight_stem and name and any(h in name for h in highlight_stem):
            mark = f' <span style="color:#c0392b;font-weight:700;">●</span>' + mark
        html += name + mark + '、'
    return html.rstrip('、')


def build_html_v2(
    name, gender, solar_date, time_str, city,
    lunar_date=None,
    bazi_pillars=None,      # ['丙午','甲午','甲寅','庚午']
    day_master=None,           # '甲木'
    wuxing=None,             # [{'name':'木','status':'偏旺'}, ...]
    ziwei_result=None,        # iztro-py 输出 dict
    conclusion_tags=None,      # ['聪明口才好','独立有主见','五行需补水']
    name_tips=None,           # '小名补水，穿戴黑色'
    dayun_list=None,          # [{'age':'0-10','pillar':'癸巳','desc':'补水幼年期'}, ...]
    current_year_fortune=None, # 流年提示文本
    template='modern',
):
    """
    生成完整 HTML 报告（v2.0）
    template: 'modern' | 'ancient'
    """
    css = CSS_ANCIENT if template == 'ancient' else CSS_MODERN
    now_str = datetime.now().strftime('%Y年%m月%d日')

    # --- 核心结论标签 ---
    tag_colors = {
        '聪明': 'tag-blue', '口才好': 'tag-blue', '表达能力强': 'tag-blue',
        '独立': 'tag-orange', '有主见': 'tag-orange', '独立有主见': 'tag-orange',
        '需补水': 'tag-red', '缺水': 'tag-red', '五行需补水': 'tag-red',
        '婚姻宜晚': 'tag-orange', '婚姻晚成': 'tag-orange',
        '聪明好学': 'tag-green', '文昌入命': 'tag-green',
    }
    conclusion_html = ''
    if conclusion_tags:
        for c in conclusion_tags:
            cls = tag_colors.get(c, 'tag-blue')
            conclusion_html += f'<span class="tag {cls}">{c}</span>\n      '

    # --- 八字四柱表格 ---
    pillar_names = ['年柱','月柱','日柱','时柱']
    bazi_rows = ''
    if bazi_pillars:
        for i, p in enumerate(bazi_pillars[:4]):
            bazi_rows += f'<tr><td><strong>{pillar_names[i]}</strong></td><td style="font-size:16px;letter-spacing:2px;">{p}</td></tr>\n'

    # --- 五行分布表格 ---
    wuxing_rows = ''
    if wuxing:
        for w in wuxing:
            n = w.get('name','')
            s = w.get('status','')
            color = '#e74c3c' if ('缺' in s or '极旺' in s) else ('#27ae60' if '旺' in s or '偏旺' in s else '#999')
            wuxing_rows += f'<tr><td>{n}</td><td style="color:{color};font-weight:700;">{s}</td></tr>\n'

    # --- 紫薇十二宫表格 ---
    ziwei_html = ''
    if ziwei_result and ziwei_result.get('十二宫'):
        ziwei_html += f'''
  <div class="section">
    <div class="section-title">紫薇斗数 · 十二宫星曜{"（古籍风）" if template=="ancient" else ""}</div>
    <div class="highlight-box">
      五行局：<strong>{ziwei_result.get("五行局","")}</strong> &nbsp;|&nbsp;
      命宫：<strong>{ziwei_result.get("命宫","")}宫</strong> &nbsp;|&nbsp;
      身宫：<strong>{ziwei_result.get("身宫","")}宫</strong>
    </div>
    <table class="star-table">
      <tr><th>宫位</th><th>主星（含庙陷）</th><th>辅星</th></tr>
'''
        palace_order = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
        palace_cn = {'子':'命宫?','丑':'兄弟宫?','寅':'夫妻宫?','卯':'子女宫?',
                     '辰':'财帛宫?','巳':'疾厄宫?','午':'交友宫?','未':'事业宫?',
                     '申':'迁移宫?','酉':'福德宫?','戌':'父母宫?','亥':'身宫?'}
        # 正确映射
        real_order = ['命宫','兄弟宫','夫妻宫','子女宫','财帛宫','疾厄宫',
                     '交友宫','事业宫','迁移宫','福德宫','父母宫','身宫']
        ziwei_data = ziwei_result['十二宫']
        # 用十二宫地支来找
        eb_to_palace = {
            '子':'命宫','丑':'兄弟宫','寅':'夫妻宫','卯':'子女宫',
            '辰':'财帛宫','巳':'疾厄宫','午':'交友宫','未':'事业宫',
            '申':'迁移宫','酉':'福德宫','戌':'父母宫','亥':'身宫',
        }
        for eb in palace_order:
            pc = eb_to_palace.get(eb, eb)
            d = ziwei_data.get(eb, {})
            major = star_html(d.get('主星', []))
            minor = star_html(d.get('辅星', []))
            ziwei_html += f'<tr><td>{pc}（{eb}）</td><td>{major}</td><td style="font-size:12px;color:#777;">{minor}</td></tr>\n'
        ziwei_html += '    </table>\n'

        # 四化
        if ziwei_result.get('四化'):
            ziwei_html += '    <div style="margin-top:14px;"><strong>生年四化：</strong>'
            for eb, huas in ziwei_result['四化'].items():
                for h in huas:
                    ziwei_html += f' {h["星曜"]}{h["四化"]}（{eb}宫）&nbsp; '
            ziwei_html += '</div>\n'
        ziwei_html += '  </div>\n'

    # --- 大运表格 ---
    dayun_html = ''
    if dayun_list:
        dayun_html += '  <div class="section">\n    <div class="section-title">大运走势</div>\n    <table>\n      <tr><th>年龄</th><th>大运</th><th>说明</th></tr>\n'
        for du in dayun_list:
            age = du.get('age','')
            yun = du.get('pillar','')
            desc = du.get('desc','')
            bg = "background:#e8f8ef;" if '水' in yun or '补水' in desc else ("background:#fef5f5;" if '土克' in desc or '忌' in desc else "")
            dayun_html += f'      <tr style="{bg}"><td>{age}</td><td>{yun}</td><td>{desc}</td></tr>\n'
        dayun_html += '    </table>\n  </div>\n'

    # --- 流年标注 ---
    current_year_html = ''
    if current_year_fortune:
        current_year_html = f'''  <div class="section">
    <div class="section-title">📅 当前流年提示（{datetime.now().year}年）</div>
    <div class="highlight-box">{current_year_fortune}</div>
  </div>\n'''

    # --- 名字补救 ---
    name_tips_html = ''
    if name_tips:
        name_tips_html = f'''  <div class="section">
    <div class="section-title">🔤 名字补救建议</div>
    <div class="highlight-box">{name_tips}</div>
  </div>\n'''

    # --- 组装完整 HTML ---
    seal_html = '<div class="seal">七<br>月</div>' if template == 'ancient' else ''

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} · 命理分析报告</title>
<style>{css}</style>
</head>
<body>
<div class="hero">
  {seal_html}
  <h1>{name} · 命理分析报告</h1>
  <div class="meta">
    <span>出生：{solar_date} {time_str}</span>
    <span>{gender} · {city}</span>
    {f'<span>农历：{lunar_date}</span>' if lunar_date else ''}
  </div>
</div>
<div class="container">

  <div class="section">
    <div class="section-title">核心结论（多流派合参）</div>
    <div class="tag-row">
      {conclusion_html}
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

  {ziwei_html}

  {name_tips_html}

  {dayun_html}

  {current_year_html}

  <div class="section">
    <div class="section-title">⚠️ 重要说明</div>
    <div class="warn-box">
      1. 八字排盘日柱由 lunarcalendar 库计算，精确可靠。<br>
      2. 紫薇斗数由 iztro-py 库排盘，星曜庙陷精准。<br>
      3. 命理分析仅供参考，个人的发展取决于教育、环境与自身努力。<br>
      4. 不同流派结论可能不同，取各流派共同认定部分最为可信。
    </div>
  </div>

  <div class="footer">
    排盘工具：AI多流派命理分析（子平/滴天髓/穷通宝鉴/神煞/盲派/紫薇斗数）<br>
    仅供参考，理性看待 ❤<br>
    生成时间：{now_str} &nbsp;|&nbsp; 模板：{"古籍宣纸风" if template=="ancient" else "现代简洁风"}
  </div>

</div>
</body>
</html>"""

    return html


# ============ CLI 入口 ============

def main():
    parser = argparse.ArgumentParser(description="命理分析报告HTML生成器 v2.0")
    parser.add_argument("--name", required=True, help="姓名")
    parser.add_argument("--gender", default="", help="性别")
    parser.add_argument("--solar", default="", help="公历出生日期")
    parser.add_argument("--time", default="", help="出生时间")
    parser.add_argument("--city", default="", help="出生城市")
    parser.add_argument("--lunar", default="", help="农历日期（可选）")
    parser.add_argument("--bazi", default="", help="四柱，逗号分隔")
    parser.add_argument("--day_master", default="", help="日主")
    parser.add_argument("--wuxing", default="", help="五行JSON字符串")
    parser.add_argument("--ziwei", default="", help="紫薇结果JSON字符串")
    parser.add_argument("--conclusion", default="", help="结论标签，逗号分隔")
    parser.add_argument("--name_tips", default="", help="名字补救建议")
    parser.add_argument("--dayun", default="", help="大运JSON字符串")
    parser.add_argument("--current_year", default="", help="流年提示文本")
    parser.add_argument("--template", default="modern", choices=["modern","ancient"], help="报告模板")
    parser.add_argument("--output", default="", help="输出HTML路径")
    args = parser.parse_args()

    # 解析参数
    name = args.name
    bazi = args.bazi.split(",") if args.bazi else None
    conclusion = [c.strip() for c in args.conclusion.split(",") if c.strip()] if args.conclusion else None
    wuxing = json.loads(args.wuxing) if args.wuxing else None
    ziwei = json.loads(args.ziwei) if args.ziwei else None
    dayun = json.loads(args.dayun) if args.dayun else None

    output_path = args.output or f"{name}-fortune-report.html"

    html = build_html_v2(
        name=name,
        gender=args.gender,
        solar_date=args.solar,
        time_str=args.time,
        city=args.city,
        lunar_date=args.lunar,
        bazi_pillars=bazi,
        day_master=args.day_master,
        wuxing=wuxing,
        ziwei_result=ziwei,
        conclusion_tags=conclusion,
        name_tips=args.name_tips,
        dayun_list=dayun,
        current_year_fortune=args.current_year,
        template=args.template,
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ HTML报告已生成：{output_path}")
    return output_path


if __name__ == "__main__":
    main()
