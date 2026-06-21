#!/usr/bin/env python3
"""
ziwei_pai_pan.py v2.0 - 精准紫薇斗数排盘（基于 iztro-py）
新增：流年/流月/大运分析
依赖：pip install iztro-py
"""

import sys
import json
from datetime import datetime

try:
    import iztro_py.astro as astro
except ImportError:
    print("ERROR: please install iztro-py first: pip install iztro-py")
    sys.exit(1)

# ===== constant mappings =====
STAR_CN = {
    'ziweiMaj': '紫微', 'tianjiMaj': '天机', 'taiyangMaj': '太阳',
    'wuquMaj': '武曲', 'tiantongMaj': '天同', 'lianzhenMaj': '廉贞',
    'tianfuMaj': '天府', 'taiyinMaj': '太阴', 'tanlangMaj': '贪狼',
    'jumenMaj': '巨门', 'tianxiangMaj': '天相', 'tianliangMaj': '天梁',
    'qishaMaj': '七杀', 'pojunMaj': '破军',
    'wenchangMin': '文昌', 'wenquMin': '文曲', 'zuofuMin': '左辅',
    'youbiMin': '右弼', 'tiankuiMin': '天魁', 'tianyueMin': '天钺',
    'hongluanMin': '红鸾', 'tianxiMin': '天喜', 'lucunMin': '禄存',
    'qingyangMin': '擎羊', 'tuoluomin': '陀罗', 'huoxingMin': '火星',
    'lingxingMin': '铃星', 'dikongMin': '地空', 'dijieMin': '地劫',
    'tianmaMin': '天马', 'jieshenMin': '解神',
}
# reverse
STAR_EN = {v: k for k, v in STAR_CN.items()}

EB_CN = {'zi':'子','chou':'丑','yin':'寅','mao':'卯',
          'chen':'辰','si':'巳','wu':'午','wei':'未',
          'shen':'申','you':'酉','xu':'戌','hai':'亥'}

PALACE_EN_CN = {
    'propertyPalace': '命宫', 'siblingsPalace': '兄弟宫',
    'spousePalace': '夫妻宫', 'childrenPalace': '子女宫',
    'wealthPalace': '财帛宫', 'healthPalace': '疾厄宫',
    'friendsPalace': '交友宫', 'careerPalace': '事业宫',
    'surfacePalace': '迁移宫', 'spiritPalace': '福德宫',
    'parentsPalace': '父母宫',
}
PALACE_CN_EN = {v: k for k, v in PALACE_EN_CN.items()}

BRIGHTNESS_CN = {'庙':'庙','旺':'旺','得':'得','平':'平',
                  '利':'利','陷':'陷','落':'落'}

EB_ORDER = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']


def _eb_to_cn(eb):
    """convert iztro earthy_branch to Chinese"""
    s = str(eb)
    for k, v in EB_CN.items():
        if k in s:
            return v
    return s


def parse_time_index(time_str):
    """convert HH:MM to iztro time_index (0-12)"""
    try:
        h = int(time_str.split(':')[0])
    except Exception:
        h = 12
    if h == 23 or h < 1:
        return 0
    elif h < 3:
        return 1
    elif h < 5:
        return 2
    elif h < 7:
        return 3
    elif h < 9:
        return 4
    elif h < 11:
        return 5
    elif h < 13:
        return 6
    elif h < 15:
        return 7
    elif h < 17:
        return 8
    elif h < 19:
        return 9
    elif h < 21:
        return 10
    elif h < 23:
        return 11
    else:
        return 12


def get_chart(solar_date, time_str, gender):
    time_idx = parse_time_index(time_str)
    return astro.by_solar(solar_date, time_idx, gender)


def get_palace_map(chart):
    """return {地支中文: palace_obj}"""
    palace_by_eb = {}
    for p in chart.palaces:
        eb = _eb_to_cn(p.earthly_branch)
        palace_by_eb[eb] = p
    return palace_by_eb


def pai_ziwei(solar_date, time_str, gender):
    """
    full ziwei chart, return structured dict
    """
    chart = get_chart(solar_date, time_str, gender)
    palace_by_eb = get_palace_map(chart)

    soul = chart.get_soul_palace()
    body = chart.get_body_palace()
    soul_eb = _eb_to_cn(soul.earthly_branch)
    body_eb = _eb_to_cn(body.earthly_branch)

    result = {
        '五行局': chart.five_elements_class,
        '命宫': soul_eb,
        '身宫': body_eb,
        '十二宫': {},
        '四化': {},
        '星曜庙陷': {},
    }

    for eb in EB_ORDER:
        p = palace_by_eb.get(eb)
        if not p:
            continue
        major = []
        minor = []
        for s in (p.major_stars or []):
            cn = STAR_CN.get(s.name, s.name)
            bright = BRIGHTNESS_CN.get(getattr(s, 'brightness', None), '')
            major.append({'name': cn, 'brightness': bright})
        for s in (p.minor_stars or []):
            cn = STAR_CN.get(s.name, s.name)
            bright = BRIGHTNESS_CN.get(getattr(s, 'brightness', None), '')
            minor.append({'name': cn, 'brightness': bright})
        pc = PALACE_EN_CN.get(p.name, p.name)
        result['十二宫'][eb] = {
            '宫位': pc,
            '主星': major,
            '辅星': minor,
        }
        # 庙陷速查
        for s in (p.major_stars or []):
            cn = STAR_CN.get(s.name, s.name)
            bright = BRIGHTNESS_CN.get(getattr(s, 'brightness', None), '平')
            result['星曜庙陷'][cn] = bright

    # 四化（通过 mutagen 属性）
    for p in chart.palaces:
        eb_cn = _eb_to_cn(p.earthly_branch)
        pc = PALACE_EN_CN.get(p.name, p.name)
        for s in (p.major_stars or []):
            if hasattr(s, 'mutagen') and s.mutagen:
                cn = STAR_CN.get(s.name, s.name)
                result['四化'].setdefault(pc, []).append({
                    '星曜': cn,
                    '四化': s.mutagen,
                })
        for s in (p.minor_stars or []):
            if hasattr(s, 'mutagen') and s.mutagen:
                cn = STAR_CN.get(s.name, s.name)
                result['四化'].setdefault(pc, []).append({
                    '星曜': cn,
                    '四化': s.mutagen,
                })

    return result, chart


def analyze_flow_year(chart, year, gender='女'):
    """
    analyze flow year (流年)
    year: int, e.g. 2026
    """
    lunar_new_year = f"{year}-2-4"  # around 立春
    time_idx = 6  # default noon
    try:
        h = chart.horoscope(lunar_new_year, time_idx)
    except Exception as e:
        return {'error': str(e)}

    y = h.yearly
    flow_year_eb = _eb_to_cn(y.earthly_branch)

    # heavenly stem Chinese
    HS_MAP = {'jia':'甲','yi':'乙','bing':'丙','ding':'丁','wu':'戊',
               'ji':'己','geng':'庚','xin':'辛','ren':'壬','gui':'癸'}
    hs_raw = str(y.heavenly_stem)
    for k, v in HS_MAP.items():
        if k in hs_raw.lower():
            flow_hs_cn = v
            break
    else:
        flow_hs_cn = hs_raw

    flow_pillar = flow_hs_cn + flow_year_eb

    # 流年命宫对应原盘宫位
    flow_soul_palace = ''
    if y.palace_names and len(y.palace_names) > 0:
        flow_soul_en = y.palace_names[0]
        flow_soul_palace = PALACE_EN_CN.get(flow_soul_en, flow_soul_en)

    # 流年四化星
    flow_sihua_stars = []
    if y.mutagen:
        for star_en in y.mutagen:
            star_cn = STAR_CN.get(star_en, star_en)
            flow_sihua_stars.append(star_cn)

    return {
        '流年干支': flow_pillar,
        '流年地支': flow_year_eb,
        '流年命宫': flow_soul_palace,
        '流年四化星': flow_sihua_stars,
        'palace_names': y.palace_names,
    }


def format_ziwei_report(zw_result, flow_year=None):
    """format ziwei report as string"""
    lines = []
    lines.append(f"五行局：{zw_result['五行局']}")
    lines.append(f"命宫：{zw_result['命宫']}宫")
    lines.append(f"身宫：{zw_result['身宫']}宫")
    lines.append("")

    lines.append("=== 十二宫主星 + 庙陷 ===")
    for eb in EB_ORDER:
        data = zw_result['十二宫'].get(eb)
        if not data:
            continue
        major = '、'.join([f"{s['name']}{s['brightness']}" for s in data['主星']]) if data['主星'] else '无主星'
        lines.append(f"{eb}宫（{data['宫位']}）：{major}")

    if zw_result['四化']:
        lines.append("")
        lines.append("=== 生年四化 ===")
        for pc, huas in zw_result['四化'].items():
            for h in huas:
                lines.append(f"  {h['星曜']} {h['四化']}（{pc}）")

    if zw_result['星曜庙陷']:
        lines.append("")
        lines.append("=== 星曜庙陷速查 ===")
        for star, bright in zw_result['星曜庙陷'].items():
            lines.append(f"  {star}：{bright}")

    if flow_year and 'error' not in flow_year:
        lines.append("")
        lines.append(f"=== {flow_year['流年干支']}年 流年分析 ===")
        lines.append(f"流年命宫：{flow_year['流年命宫']}")
        if flow_year['流年四化星']:
            lines.append(f"流年四化星：{', '.join(flow_year['流年四化星'])}")

    return '\n'.join(lines)


if __name__ == '__main__':
    result, chart = pai_ziwei('2026-6-9', '12:42', '女')
    print(format_ziwei_report(result))

    # flow year analysis
    fy = analyze_flow_year(chart, 2026)
    print(f"\n=== 2026年流年 ===")
    print(f"流年干支：{fy.get('流年干支')}")
    print(f"流年命宫：{fy.get('流年命宫')}")
