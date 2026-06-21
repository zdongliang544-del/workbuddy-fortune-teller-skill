#!/usr/bin/env python3
"""
iztro-py 紫薇斗数排盘封装
依赖：pip install iztro-py
"""
import sys
import json
from datetime import datetime

try:
    import iztro_py.astro as astro
except ImportError:
    print("ERROR: 请先安装 iztro-py：pip install iztro-py")
    sys.exit(1)

# ===== 中英文映射 =====
STAR_CN = {
    'ziweiMaj': '紫微', 'tianjiMaj': '天机', 'taiyangMaj': '太阳',
    'wuquMaj': '武曲', 'tiantongMaj': '天同', 'lianzhenMaj': '廉贞',
    'tianfuMaj': '天府', 'taiyinMaj': '太阴', 'tanlangMaj': '贪狼',
    'jumenMaj': '巨门', 'tianxiangMaj': '天相', 'tianliangMaj': '天梁',
    'qishaMaj': '七杀', 'pojunMaj': '破军',
    'wenchangMin': '文昌', 'wenquMin': '文曲', 'zuofuMin': '左辅',
    'youbiMin': '右弼', 'tiankuiMin': '天魁', 'tianyueMin': '天钺',
    'hongluanMin': '红鸾', 'tianxiMin': '天喜', 'lucunMin': '禄存',
    'qingyangMin': '擎羊', 'tuoluoMin': '陀罗', 'huoxingMin': '火星',
    'lingxingMin': '铃星', 'dikongMin': '地空', 'dijieMin': '地劫',
    'tianmaMin': '天马', 'jieshenMin': '解神',
    'luaxingMin': '禄存', 'tianchuMin': '天厨', 'yueboMin': '月波',
}
# 地支后缀去掉
EB_CN = {'zi': '子', 'chou': '丑', 'yin': '寅', 'mao': '卯',
          'chen': '辰', 'si': '巳', 'wu': '午', 'wei': '未',
          'shen': '申', 'you': '酉', 'xu': '戌', 'hai': '亥'}

# 十二宫顺序（地支序）
PALACE_ORDER = ['命宫','兄弟宫','夫妻宫','子女宫','财帛宫','疾厄宫',
                '交友宫','事业宫','迁移宫','福德宫','父母宫','身宫']

BRIGHTNESS_CN = {'庙': '庙', '旺': '旺', '得': '得', '平': '平',
                  '利': '利', '陷': '陷', '落': '落', None: '', '': ''}


def parse_time_index(hour_str):
    """将时间字符串转为iztro的time_index"""
    try:
        h = int(hour_str.split(':')[0])
    except Exception:
        h = 12
    # time_index: 0=早子 1=丑 2=寅 3=卯 4=辰 5=巳 6=午 7=未 8=申 9=酉 10=戌 11=亥 12=晚子
    if h == 23 or h < 1:
        return 0   # 早子时
    elif h < 3:
        return 1   # 丑
    elif h < 5:
        return 2   # 寅
    elif h < 7:
        return 3   # 卯
    elif h < 9:
        return 4   # 辰
    elif h < 11:
        return 5   # 巳
    elif h < 13:
        return 6   # 午
    elif h < 15:
        return 7   # 未
    elif h < 17:
        return 8   # 申
    elif h < 19:
        return 9   # 酉
    elif h < 21:
        return 10  # 戌
    elif h < 23:
        return 11  # 亥
    else:
        return 12  # 晚子


def pai_ziwei(solar_date, time_str, gender):
    """
    排紫薇斗数盘
    solar_date: 'YYYY-M-D' 或 'YYYY-MM-DD'
    time_str: '12:42' 格式
    gender: '男' 或 '女'
    """
    time_idx = parse_time_index(time_str)
    chart = astro.by_solar(solar_date, time_idx, gender)

    soul = chart.get_soul_palace()
    body = chart.get_body_palace()
    soul_eb = soul.earthly_branch.replace('Earthly', '') if isinstance(soul.earthly_branch, str) else soul.earthly_branch
    body_eb = body.earthly_branch.replace('Earthly', '') if isinstance(body.earthly_branch, str) else body.earthly_branch

    result = {
        '五行局': chart.five_elements_class,
        '命宫': EB_CN.get(soul_eb, soul_eb),
        '身宫': EB_CN.get(body_eb, body_eb),
        '十二宫': {},
        '四化': {},
    }

    # 十二宫（按地支序排列）
    eb_order = ['zi','chou','yin','mao','chen','si','wu','wei','shen','you','xu','hai']
    palace_by_eb = {p.earthly_branch.replace('Earthly',''): p for p in chart.palaces}

    for eb_en in eb_order:
        eb_cn = EB_CN.get(eb_en, eb_en)
        p = palace_by_eb.get(eb_en)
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
        result['十二宫'][eb_cn] = {
            '主星': major,
            '辅星': minor,
        }

    # 四化：查四化星曜落宫
    # 年干四化映射（简化，实际应根据年干动态计算）
    # 这里通过查星曜的mutagen属性来获取
    for p in chart.palaces:
        eb_cn = EB_CN.get(p.earthly_branch.replace('Earthly',''), p.earthly_branch)
        for s in (p.major_stars or []):
            if hasattr(s, 'mutagen') and s.mutagen:
                cn = STAR_CN.get(s.name, s.name)
                result['四化'].setdefault(eb_cn, []).append({
                    '星曜': cn,
                    '四化': s.mutagen,
                })
        for s in (p.minor_stars or []):
            if hasattr(s, 'mutagen') and s.mutagen:
                cn = STAR_CN.get(s.name, s.name)
                result['四化'].setdefault(eb_cn, []).append({
                    '星曜': cn,
                    '四化': s.mutagen,
                })

    return result


def format_report(zw_result):
    """格式化输出紫薇报告"""
    lines = []
    lines.append(f"五行局：{zw_result['五行局']}")
    lines.append(f"命宫：{zw_result['命宫']}宫")
    lines.append(f"身宫：{zw_result['身宫']}宫")
    lines.append("")
    lines.append("=== 十二宫主星 + 庙陷 ===")
    for eb, data in zw_result['十二宫'].items():
        major = '、'.join([f"{s['name']}{s['brightness']}" for s in data['主星']]) if data['主星'] else '无主星'
        minor = '、'.join([f"{s['name']}{s['brightness']}" for s in data['辅星'][:3]]) if data['辅星'] else ''
        line = f"{eb}宫：{major}"
        if minor:
            line += f" | 辅星：{minor}"
        lines.append(line)
    if zw_result['四化']:
        lines.append("")
        lines.append("=== 四化 ===")
        for eb, huas in zw_result['四化'].items():
            for h in huas:
                lines.append(f"  {h['星曜']} {h['四化']}（{eb}宫）")
    return '\n'.join(lines)


if __name__ == '__main__':
    # CLI测试
    if len(sys.argv) >= 4:
        solar = sys.argv[1]
        time_str = sys.argv[2]
        gender = sys.argv[3]
    else:
        solar = '2026-6-9'
        time_str = '12:42'
        gender = '女'
    result = pai_ziwei(solar, time_str, gender)
    print(format_report(result))
    print("\n=== JSON ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))
