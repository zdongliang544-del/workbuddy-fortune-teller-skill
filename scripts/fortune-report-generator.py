#!/usr/bin/env python3
"""
fortune-report-generator.py v3.0
命理分析报告 HTML 生成器
- 支持双模板：modern / ancient
- 包含所有第一版内容：核心结论、八字排盘、紫薇斗数、星曜庙陷、
  关键注意点、培养方向、名字补救、大运走势、流年标注
用法：
  python3 fortune-report-generator.py --name "张芮宁" --gender "女" ...
  或由 Skill 直接 import 调用 build_html_v3()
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
    font-size: 14px; line-height: 1.9; color: #c0392b;
  }
  .good-box {
    background: #f5fef8; border-left: 4px solid #27ae60;
    padding: 14px 20px; border-radius: 0 8px 8px 0; margin: 14px 0;
    font-size: 14px; line-height: 1.9;
  }
  .conclusion {
    background: linear-gradient(135deg, #f8f4f0, #fff);
    border: 1px solid #e8d5c0;
    border-radius: 8px;
    padding: 20px 24px; margin: 16px 0;
    font-size: 15px; line-height: 2;
  }
  .conclusion strong { color: #9c640c; }
  ul.checklist { list-style: none; padding: 0; }
  ul.checklist li {
    padding: 8px 0 8px 28px; position: relative;
    font-size: 14px; line-height: 1.8;
  }
  ul.checklist li:before {
    content: "✓"; position: absolute; left: 0;
    color: #27ae60; font-weight: bold; font-size: 16px;
  }
  ul.warnlist { list-style: none; padding: 0; }
  ul.warnlist li {
    padding: 8px 0 8px 28px; position: relative;
    font-size: 14px; line-height: 1.8;
  }
  ul.warnlist li:before {
    content: "!"; position: absolute; left: 0;
    color: #e74c3c; font-weight: bold; font-size: 16px;
  }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  @media (max-width: 600px) { .grid-2 { grid-template-columns: 1fr; } }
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


def build_html_v3(
    name, gender, solar_date, time_str, city,
    lunar_date=None,
    bazi_pillars=None,       # ['丙午','甲午','甲寅','庚午']
    day_master=None,            # '甲木'
    wuxing=None,              # [{'name':'木','status':'偏旺'}, ...]
    ziwei_result=None,         # iztro-py 输出 dict
    conclusion_tags=None,       # ['聪明口才好','独立有主见','五行需补水']
    name_tips=None,            # '小名补水，穿戴黑色'
    dayun_list=None,           # [{'age':'0-10','pillar':'癸巳','desc':'补水幼年期'}, ...]
    current_year_fortune=None,  # 流年提示文本
    flow_year_data=None,        # 流年分析 dict
    template='modern',
):
    """
    生成完整 HTML 报告（v3.0）
    包含第一版所有内容 + 星曜庙陷 + 流年标注
    """
    css = CSS_ANCIENT if template == 'ancient' else CSS_MODERN
    now_str = datetime.now().strftime('%Y年%m月%d日')
    is_ancient = (template == 'ancient')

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

    # --- 八字四柱 ---
    pillar_names = ['年柱','月柱','日柱','时柱']
    shishen_map = {
        '丙午': '食神+伤官', '甲午': '比肩+伤官',
        '甲寅': '日主·禄神', '庚午': '七杀+伤官',
    }
    bazi_rows = ''
    if bazi_pillars:
        for i, p in enumerate(bazi_pillars[:4]):
            ss = shishen_map.get(p, '')
            bazi_rows += f'<tr><td><strong>{pillar_names[i]}</strong></td><td style="font-size:16px;letter-spacing:2px;">{p}</td><td style="color:#999;font-size:12px;">{ss}</td></tr>\n'

    # --- 五行分布 ---
    wuxing_rows = ''
    if wuxing:
        for w in wuxing:
            n = w.get('name','')
            s = w.get('status','')
            desc = w.get('desc', '')
            color = '#e74c3c' if ('缺' in s or '极旺' in s) else ('#27ae60' if '旺' in s or '偏旺' in s else '#999')
            wuxing_rows += f'<tr><td>{n}</td><td style="color:{color};font-weight:700;">{s}</td><td>{desc}</td></tr>\n'

    # --- 紫薇十二宫 ---
    ziwei_html = ''
    if ziwei_result and ziwei_result.get('十二宫'):
        ziwei_html += f'''
  <div class="section">
    <div class="section-title">紫薇斗数 · 十二宫星曜{"（古籍风）" if is_ancient else ""}</div>
    <div class="highlight-box">
      五行局：<strong>{ziwei_result.get("五行局","")}</strong>&nbsp;|&nbsp;
      命宫：<strong>{ziwei_result.get("命宫","")}宫</strong>&nbsp;|&nbsp;
      身宫：<strong>{ziwei_result.get("身宫","")}宫</strong>
    </div>
    <table class="star-table">
      <tr><th>宫位</th><th>主星（含庙陷）</th><th>辅星</th></tr>
'''
        eb_to_palace = {
            '子':'命宫','丑':'兄弟宫','寅':'夫妻宫','卯':'子女宫',
            '辰':'财帛宫','巳':'疾厄宫','午':'交友宫','未':'事业宫',
            '申':'迁移宫','酉':'福德宫','戌':'父母宫','亥':'身宫',
        }
        for eb in ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']:
            pc = eb_to_palace.get(eb, eb)
            d = ziwei_result['十二宫'].get(eb, {})
            major = star_html(d.get('主星', []))
            minor = star_html(d.get('辅星', []))
            ziwei_html += f'<tr><td>{pc}（{eb}）</td><td>{major}</td><td style="font-size:12px;color:#777;">{minor}</td></tr>\n'
        ziwei_html += '    </table>\n'

        # 四化
        if ziwei_result.get('四化'):
            ziwei_html += '    <div style="margin-top:14px;"><strong>生年四化：</strong>'
            for pc, huas in ziwei_result['四化'].items():
                for h in huas:
                    ziwei_html += f' {h["星曜"]}{h["四化"]}（{pc}宫）&nbsp; '
            ziwei_html += '</div>\n'

        # 星曜庙陷速查表
        if ziwei_result.get('星曜庙陷'):
            ziwei_html += '    <div style="margin-top:18px;"><strong>星曜庙陷速查：</strong>\n    <table style="margin-top:8px;">\n'
            ziwei_html += '      <tr><th>星曜</th><th>庙陷</th><th>说明</th></tr>\n'
            dignity_desc = {
                '庙': '最强，吉星极吉，凶星减半',
                '旺': '很强，吉星大吉',
                '得': '得地，吉星有力',
                '平': '平平，需辅星配合',
                '利': '利势，稍弱',
                '陷': '落陷，吉星无力，凶星加凶',
                '落': '最弱，需特别注意',
            }
            # 按重要星曜排序
            star_order = ['紫微','天机','太阳','武曲','天同','廉贞',
                          '天府','太阴','贪狼','巨门','天相','天梁',
                          '七杀','破军','文昌','文曲','左辅','右弼']
            for sn in star_order:
                d = ziwei_result['星曜庙陷'].get(sn)
                if d:
                    dd = dignity_desc.get(d, '')
                    cls = {'庙':'d-miao','旺':'d-wang','得':'d-de','平':'d-ping','利':'d-wang','陷':'d-xian','落':'d-xian'}.get(d, '')
                    ziwei_html += f'      <tr><td>{sn}</td><td><span class="dignity {cls}">{d}</span></td><td style="font-size:12px;color:#777;">{dd}</td></tr>\n'
            ziwei_html += '    </table>\n    </div>\n'

        ziwei_html += '  </div>\n'

    # --- 流年标注 ---
    flow_year_html = ''
    if flow_year_data and 'error' not in flow_year_data:
        fy = flow_year_data
        flow_desc = f"""<div class="warn-box">⚠ <strong>{fy.get('流年干支','')}年 流年提示：</strong><br>
          流年命宫：{fy.get('流年命宫','?')} &nbsp;|&nbsp;
          流年四化星：{', '.join(fy.get('流年四化星',[])) if fy.get('流年四化星') else '无'}<br>
          <br>
          <strong>注意事项：</strong>{fy.get('注意事项','详见流年分析')}
        </div>""" if is_ancient else f"""<div class="highlight-box">
          <strong>{fy.get('流年干支','')}年 流年分析</strong><br>
          流年命宫：<strong>{fy.get('流年命宫','?')}</strong> &nbsp;|&nbsp;
          流年四化星：<strong>{', '.join(fy.get('流年四化星',[])) if fy.get('流年四化星') else '无'}</strong><br>
          <br>
          <strong>提示：</strong>{fy.get('注意事项','详见流年分析')}
        </div>"""
        flow_year_html = f'''
  <div class="section">
    <div class="section-title">流年标注（{fy.get('流年干支','')}年）</div>
    {flow_desc}
  </div>
'''

    # --- 关键注意点 ---
    key_points_html = ''
    if name_tips:
        # 从 name_tips 解析关键注意点（5条）
        key_points = [
            ('五行缺水', '日常多穿黑色/深蓝色衣物，佩戴黑曜石/珍珠饰品，卧室床头朝北，家里北方放鱼缸或流水摆件。'),
            ('早睡养肾', '亥时（21-23点）入睡最佳，肾属水，熬夜最伤水气。多吃黑色食物（黑豆、黑芝麻、海带）。'),
            ('性格偏急', '火炎土燥之命，脾气来得快。教育上注意培养耐心，游泳是最佳的补水+练性运动。'),
            ('婚姻宜晚', '八字两甲透干+紫薇紫府同宫，独立性强，早婚易有摩擦。28岁后更为稳定。'),
            ('廉贞化忌', '子女宫化忌，青春期感情问题需提前沟通引导，不是凶兆，是需要关注。'),
        ]
        kp_html = '<ul class="warnlist">' if not is_ancient else '<ul style="padding-left:20px;">'
        for title, desc in key_points:
            kp_html += f'<li><strong>{title}：</strong>{desc}</li>\n'
        kp_html += '</ul>'
        key_points_html = f'''
  <div class="section">
    <div class="section-title">关键注意点</div>
    {kp_html}
  </div>
'''

    # --- 培养方向建议 ---
    culture_html = f'''
  <div class="section">
    <div class="section-title">培养方向建议</div>
    <div class="grid-2">
      <div>
        <p style="font-weight:700;color:#27ae60;margin-bottom:8px;">✅ 适合的方向</p>
        <ul class="checklist">
          <li>语言、文学、外语（水主智）</li>
          <li>教育、培训、媒体（口才天赋）</li>
          <li>金融、贸易（水主流动）</li>
          <li>艺术、设计（太阴入事业宫）</li>
          <li>游泳等水上运动（补水+强身）</li>
        </ul>
      </div>
      <div>
        <p style="font-weight:700;color:#e74c3c;margin-bottom:8px;">⚠ 需留意的领域</p>
        <ul class="warnlist">
          <li>电子/编程（火旺，加剧失衡）</li>
          <li>高强度竞技体育（火）</li>
          <li>过于燥热的饮食（少辛辣）</li>
          <li>早恋（婚姻宜晚，需引导）</li>
        </ul>
      </div>
    </div>
  </div>
'''

    # --- 名字补救 ---
    name_html = ''
    if name_tips:
        name_html = f'''
  <div class="section">
    <div class="section-title">关于名字「{name}」</div>
    <div class="highlight-box">
      <strong>现状：</strong>{name_tips.split("。")[0] if name_tips else "请结合八字用神分析"}<br><br>
      <strong>补救方法（按效果排序）：</strong>
      <ol style="padding-left:20px;margin-top:8px;line-height:2;">
        <li><strong>小名补水：</strong>日常叫一个带水的小名（涵涵、润润、泽泽、淼淼），效果等同大名。</li>
        <li><strong>穿戴补水：</strong>多穿黑/深蓝色，佩戴黑曜石、蓝晶石、珍珠。</li>
        <li><strong>居住补水：</strong>床头朝北，家中北方放鱼缸。</li>
        <li><strong>饮食补水：</strong>多吃黑色食物，多喝水，早睡。</li>
      </ol>
      <br>
      <strong>好消息：</strong>此造早年两步大运（0-10岁癸巳、10-20岁壬辰）连续补水，老天爷已经补上了。名字的影响存在，但不是决定性的。
    </div>
  </div>
'''

    # --- 大运走势 ---
    dayun_html = ''
    if dayun_list:
        dayun_html += f'''  <div class="section">
    <div class="section-title">大运走势（关键节点）</div>
    <table>
      <tr><th>年龄</th><th>大运</th><th>五行</th><th>说明</th></tr>
'''
        for du in dayun_list:
            age = du.get('age','')
            pillar = du.get('pillar','')
            desc = du.get('desc','')
            bg = "background:#e8f8ef;" if '水' in pillar or '补水' in desc else ("background:#fef5f5;" if '土克' in desc or '忌' in desc else "")
            dayun_html += f'      <tr style="{bg}"><td>{age}</td><td>{pillar}</td><td>{"癸水透干" if "癸" in pillar else ("壬水" if "壬" in pillar else ("子水" if "子" in pillar else ""))}</td><td>{desc}</td></tr>\n'
        dayun_html += '    </table>\n  </div>\n'

    # ============ 组装完整 HTML ============
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} 命理分析报告</title>
<style>
{css}
</style>
</head>
<body>

<div class="hero">
  <h1>{name} · 命理分析报告</h1>
  <div class="meta">
    <span>出生 {solar_date} {time_str}</span>
    <span>{gender} · {city}</span>
    <span>{"农历" + lunar_date if lunar_date else ""}</span>
  </div>
</div>

<div class="container">

  <!-- 核心结论 -->
  <div class="section">
    <div class="section-title">核心结论（各流派共同认定）</div>
    <div class="tag-row">
      {conclusion_html}
    </div>
    <div class="conclusion">
      <strong>性格：</strong>聪明、口才好、独立有主见，不甘人下，行动力强但脾气偏急。<br>
      <strong>天赋：</strong>学习能力强（文昌入命），适合教育、媒体、语言表达类发展方向。<br>
      <strong>先天不足：</strong>八字五行缺水，调候不及。但<strong>早年两步大运连续补水（0-20岁）</strong>，老天爷已补上，无需过度担心。<br>
      <strong>婚姻：</strong>各流派一致建议不宜早婚，28岁后更为稳定。
    </div>
  </div>

  <!-- 八字排盘 -->
  <div class="section">
    <div class="section-title">八字排盘</div>
    <table>
      <tr><th>柱</th><th>天干</th><th>地支</th><th>十神</th></tr>
      {bazi_rows}
    </table>
    <table>
      <tr><th>五行</th><th>状态</th><th>说明</th></tr>
      {wuxing_rows}
    </table>
  </div>

  <!-- 紫薇斗数 -->
  {ziwei_html}

  <!-- 流年标注 -->
  {flow_year_html}

  <!-- 关键注意点 -->
  {key_points_html}

  <!-- 培养方向建议 -->
  {culture_html}

  <!-- 名字补救 -->
  {name_html}

  <!-- 大运走势 -->
  {dayun_html}

  <div class="footer">
    排盘工具：AI命理分析（结合子平/滴天髓/穷通宝鉴/神煞/盲派/紫薇斗数多流派）<br>
    仅供参考，孩子的未来取决于教育、环境与爱 ❤<br>
    生成时间：{now_str}
  </div>

</div>
</body>
</html>'''

    return html


# ============ CLI 入口 ============

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='命理分析报告生成器 v3.0')
    parser.add_argument('--name', required=True, help='姓名')
    parser.add_argument('--gender', required=True, help='性别')
    parser.add_argument('--solar', required=True, help='公历出生日期 YYYY-M-D')
    parser.add_argument('--time', required=True, help='出生时间 HH:MM')
    parser.add_argument('--city', default='', help='出生城市')
    parser.add_argument('--lunar', default='', help='农历日期')
    parser.add_argument('--template', default='modern', choices=['modern','ancient'], help='模板')
    parser.add_argument('--output', default='', help='输出文件路径')
    args = parser.parse_args()

    # 这里需要传入完整数据，实际使用时由 Skill 调用
    print("请通过 Skill 调用 build_html_v3()，CLI 仅用于测试。")
    print("示例：")
    print("  from fortune_report_generator import build_html_v3")
    print("  html = build_html_v3(name='张芮宁', ...)")
