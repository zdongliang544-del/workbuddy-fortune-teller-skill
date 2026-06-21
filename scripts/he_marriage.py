#!/usr/bin/env python3
"""
he_marriage.py v1.0 — 八字合婚分析
用法：python3 he_marriage.py
或由 Skill 调用 he_marriage(bazi1, bazi2, dm1, dm2, year1, year2)
"""
# ===== 常数字典（全大写）=====
SHENGXIAO = {'子':'鼠','丑':'牛','寅':'虎','卯':'兔','辰':'龙','巳':'蛇',
              '午':'马','未':'羊','申':'猴','酉':'鸡','戌':'狗','亥':'猪'}
LIU_HE = {'子':'丑','丑':'子','寅':'亥','亥':'寅','卯':'戌','戌':'卯',
           '辰':'酉','酉':'辰','巳':'申','申':'巳','午':'未','未':'午'}
SAN_HE = {'申':['子','辰'],'子':['申','辰'],'辰':['申','子'],
           '亥':['卯','未'],'卯':['亥','未'],'未':['亥','卯'],
           '寅':['午','戌'],'午':['寅','戌'],'戌':['寅','午'],
           '巳':['酉','丑'],'酉':['巳','丑'],'丑':['巳','酉']}
LIU_CHONG = {'子':'午','午':'子','丑':'未','未':'丑','寅':'申','申':'寅',
                 '卯':'酉','酉':'卯','辰':'戌','戌':'辰','巳':'亥','亥':'巳'}
LIU_HAI = {'子':'未','未':'子','丑':'午','午':'丑','寅':'巳','巳':'寅',
             '卯':'辰','辰':'卯','申':'亥','亥':'申','酉':'戌','戌':'酉'}

# 天干五合
TIAN_GAN_HE = {'甲':'己','己':'甲','乙':'庚','庚':'乙','丙':'辛','辛':'丙',
                   '丁':'壬','壬':'丁','戊':'癸','癸':'戊'}

# 五行
WUXING_SHENG = {'木':'火','火':'土','土':'金','金':'水','水':'木'}
WUXING_KE    = {'木':'土','土':'水','水':'火','火':'金','金':'木'}

# 天干→五行
TG_WX = {'甲':'木','乙':'木','丙':'火','丁':'火','戊':'土','己':'土','庚':'金','辛':'金','壬':'水','癸':'水'}
# 地支本气→五行（简化）
DZ_WX = {'子':'水','丑':'土','寅':'木','卯':'木','辰':'土','巳':'火',
              '午':'火','未':'土','申':'金','酉':'金','戌':'土','亥':'水'}

def get_shengxiao(year_pillar):
    """年柱地支→生肖"""
    dz = year_pillar[1] if len(year_pillar) >= 2 else ''
    return SHENGXIAO.get(dz, '')

def analyze_shengxiao(sx1, sx2):
    if not sx1 or not sx2:
        return {'relation':'（未知）','score':50,'desc':''}
    if LIU_HE.get(sx1) == sx2:
        return {'relation':'六合','score':95,'desc':f'{sx1}与{sx2}六合，天作之合'}
    if sx2 in SAN_HE.get(sx1, []):
        return {'relation':'三合','score':85,'desc':f'{sx1}与{sx2}三合，互助互利'}
    if LIU_CHONG.get(sx1) == sx2:
        return {'relation':'六冲','score':30,'desc':f'{sx1}与{sx2}六冲，需多加包容'}
    if LIU_HAI.get(sx1) == sx2:
        return {'relation':'六害','score':45,'desc':f'{sx1}与{sx2}六害，平时多沟通'}
    return {'relation':'普通','score':65,'desc':'生肖无特殊刑冲，平常相处即可'}

def count_wuxing(bazi):
    """统计八字五行分布"""
    cnt = {'木':0,'火':0,'土':0,'金':0,'水':0}
    for pillar in bazi:
        if len(pillar) >= 1:
            cnt[TG_WX.get(pillar[0], '木')] += 1
        if len(pillar) >= 2:
            cnt[DZ_WX.get(pillar[1], '土')] += 1
    return cnt

def analyze_wuxing(bazi1, bazi2):
    wx1 = count_wuxing(bazi1)
    wx2 = count_wuxing(bazi2)
    score = 70
    complement = []
    for wx in ['木','火','土','金','水']:
        if wx1[wx] < 2 and wx2[wx] >= 3:
            score += 8
            complement.append(f'对方{wx}旺，补你{wx}不足')
        elif wx1[wx] >= 3 and wx2[wx] < 2:
            score += 5
            complement.append(f'你{wx}旺，需注意对方承受力')
    return {
        'score': min(score, 100),
        'wx1': wx1, 'wx2': wx2,
        'complement': complement,
        'desc': '、'.join(complement) if complement else '五行分布较为均衡，无明显互补或冲突'
    }

def analyze_day_master(dm1, dm2):
    if not dm1 or not dm2:
        return {'score':60,'desc':''}
    wx1 = TG_WX.get(dm1[0], '木')
    wx2 = TG_WX.get(dm2[0], '木')
    if WUXING_SHENG.get(wx1) == wx2:
        return {'score':85,'desc':f'对方日主{wx2}生日主{wx1}，对方愿意付出'}
    elif WUXING_KE.get(wx1) == wx2:
        return {'score':50,'desc':f'日主{wx1}克{wx2}，你主导性较强，需多体谅对方'}
    elif WUXING_KE.get(wx2) == wx1:
        return {'score':55,'desc':f'对方{wx2}克日主{wx1}，对方对你有约束力，好坏参半'}
    else:
        return {'score':70,'desc':f'日主{wx1}与{wx2}比旺，相互扶持，关系平等'}

def he_marriage(bazi1, bazi2, day_master1, day_master2, year1, year2):
    sx1 = get_shengxiao(year1)
    sx2 = get_shengxiao(year2)
    r_sx = analyze_shengxiao(sx1, sx2)
    r_wx = analyze_wuxing(bazi1, bazi2)
    r_dm = analyze_day_master(day_master1, day_master2)

    total = int(r_sx['score']*0.25 + r_wx['score']*0.40 + r_dm['score']*0.35)

    if total >= 85:
        rating = '天作之合 ❤'
        rc = 'green'
    elif total >= 70:
        rating = '良好配对 ✅'
        rc = 'blue'
    elif total >= 55:
        rating = '需要磨合 ⚠️'
        rc = 'orange'
    else:
        rating = '需多加注意 ❌'
        rc = 'red'

    tips = []
    if total >= 80:
        tips.append('整体匹配度较高，适合共同发展、互相成就')
    elif total >= 65:
        tips.append('整体匹配度良好，相处中多注意沟通方式即可')
    else:
        tips.append('两人八字差异较大，建议多磨合，不要急于定论')
    if r_sx['score'] <= 40:
        tips.append(f"生肖{r_sx['relation']}：{r_sx['desc']}")
    if r_wx['complement']:
        tips.append(f"五行互补：{r_wx['desc']}")

    return {
        'total_score': total, 'rating': rating, 'rating_color': rc,
        'shengxiao': r_sx, 'wuxing': r_wx, 'day_master': r_dm,
        'tips': tips,
    }

def format_result(res, name1='一方', name2='另一方'):
    lines = [
        f'=== {name1} ❤ {name2} 合婚分析 ===',
        f"匹配度：{res['total_score']}分/100  {res['rating']}",
        '',
        f"[生肖] {res['shengxiao']['relation']}（{res['shengxiao']['score']}分）",
        f"  {res['shengxiao']['desc']}",
        '',
        f"[五行互补]（{res['wuxing']['score']}分）",
        f"  {res['wuxing']['desc']}",
        '',
        f"[日主关系]（{res['day_master']['score']}分）",
        f"  {res['day_master']['desc']}",
        '',
        '[建议]',
    ]
    for t in res['tips']:
        lines.append(f'  • {t}')
    return '\n'.join(lines)

if __name__ == '__main__':
    # 测试
    r1 = ['丙午','甲午','甲寅','庚午']
    r2 = ['乙巳','己卯','癸未','丙辰']
    res = he_marriage(r1, r2, '甲木', '癸水', '丙午', '乙巳')
    print(format_result(res, '张芮宁', '假设对象'))
