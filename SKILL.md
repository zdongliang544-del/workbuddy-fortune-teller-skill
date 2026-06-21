---
title: "Fortune Teller — 多流派命理分析报告生成器"
summary: "输入生辰八字，AI手算排盘，多流派分析（子平/滴天髓/穷通宝鉴/神煞/盲派/紫薇斗数），输出精美HTML/PDF报告"
read_when:
  - 用户要求排八字、紫薇斗数
  - 用户要求生成命理分析报告
  - 用户提到「命理」「排盘」「八字」「紫薇」
  - 用户要求名字分析、运势分析
---

# Fortune Teller Skill

## 触发词

### 基础排盘
- 帮我排盘 / 八字排盘 / 紫薇排盘
- 生成命理报告 / 命理分析
- 我的生日是XXX，帮我看看命理

### 名字分析
- 我的名字是XXX，帮我分析
- 这个名字对我八字有帮助吗
- 改名建议

### 运势分析（NEW）
- 我今年的运势怎么样
- 流年分析 / 本月运势
- 帮我看最近运程

## 环境依赖

```bash
# 核心依赖（必须）
pip install iztro-py lunarcalendar

# PDF输出（可选）
brew install wkhtmltopdf
# 或 pip install weasyprint
```

---

## 输入格式

必须从用户获取以下信息（缺失则询问）：
1. **出生日期**：公历或农历均可，格式 `YYYY年M月D日`
2. **出生时辰**：24小时制或地支（子时/丑时...），精确到分钟更佳
3. **出生地点**：城市名（用于真太阳时校正）
4. **性别**：男/女

**名字分析**需额外获取名字。

---

## 核心工作流程

### Step 1：解析出生信息

**真太阳时校正：**
- 中国时区统一用北京时间（东经120°）
- 出生地经度与120°E每差1°，时间差4分钟
- 西部地区（新疆、西藏）需特别注意
- 校正后若跨时辰，时柱需重排

**农历转换：**
```python
from lunarcalendar import Converter
# 公历转农历
lunar = Converter.Solar2Lunar(year, month, day)
# 获取节气（月令）
solar_term = Converter.get_solar_term(year, month, day)
```

### Step 2：八字排盘

**排四柱：**
1. 年柱：以立春为界（非春节），查 `references/fortune-core.md` 六十甲子表
2. 月柱：以节气为界，查「年上起月表」
3. 日柱：用 `lunarcalendar` 库精确计算
4. 时柱：查「日上起时表」（五鼠遁）

**分析：**
- 日主（日干）强弱判断
- 五行分布（天干+地支本气+藏干）
- 十神配置
- 格局判断（正格/变格/从格）

### Step 3：紫薇斗数排盘（使用 iztro-py，高精度）

**调用 `scripts/ziwei_pai_pan.py`：**

```python
from scripts.ziwei_pai_pan import pai_ziwei

result = pai_ziwei(
    solar_date='2026-6-9',
    time_str='12:42',
    gender='女'
)
# result 包含：命宫、身宫、五行局、十二宫主星+庙陷、四化
```

**输出内容：**
- 命宫主星 + 庙陷（精准到每颗星）
- 身宫位置
- 十二宫星曜分布
- 生年四化落宫
- 流年命宫（当前年份）

### Step 4：多流派分析

**必须输出以下六个流派的分析：**

| 流派 | 核心逻辑 | 关键输出 |
|------|----------|----------|
| 子平正宗派 | 日主强弱→用神→格局 | 用神、忌神、格局名称 |
| 滴天髓派 | 全局气势流通，不拘身强身弱 | 气势走向、调候急缓 |
| 穷通宝鉴派 | 月令调候为第一优先级 | 调候用神、及格/不及格 |
| 神煞派 | 文昌/桃花/贵人/驿马/空亡 | 神煞列表+含义 |
| 盲派 | 干支组合取象，直断 | 关键「象」的解读 |
| 紫薇斗数 | iztro-py精准排盘+四化 | 命宫主星、四化落宫、关键宫位 |

### Step 5：生成HTML报告

**调用 `scripts/fortune-report-generator.py` 生成HTML**

报告结构（默认现代风格）：
```
[Hero区 - 深蓝渐变]
  标题：XXX · 命理分析报告
  出生信息标签（日期/性别/地点）

[核心结论]
  各流派共同认定的结论（标签式展示）
  
[八字排盘]
  四柱表格 + 五行分布表格

[紫薇斗数要点]
  命宫/身宫/五行局 + 十二宫星曜表格（含庙陷）

[关键注意点]
  五行补救 / 性格引导 / 婚姻 / 健康

[培养方向]
  适合方向 ✅ / 需留意领域 ⚠

[名字补救]（若提供名字）
  小名补救 / 穿戴 / 居住 / 饮食

[大运走势]
  年龄-大运-五行-说明 表格

[流年标注]（NEW）
  当前年份运势要点
```

**报告模板切换：**
- 默认：`template='modern'`（深蓝+暖橙）
- 古籍风格：`template='ancient'`（宣纸底色+墨色，见 `references/ancient-template.css`）

### Step 6：PDF转换（可选）

```bash
wkhtmltopdf --enable-local-file-access \
  --page-size A4 \
  {name}-fortune-report.html \
  {name}-fortune-report.pdf
```

### Step 7：输出与说明

**必须附带以下说明：**
1. 八字排盘日柱由 `lunarcalendar` 库计算，精确可靠
2. 紫薇斗数由 `iztro-py` 库排盘，星曜庙陷精准
3. 命理分析仅供参考，个人发展取决于教育、环境与自身努力
4. 不同流派结论可能不同，取交集（共同认定）部分最为可信

---

## 核心工作流程

**触发：** 用户输入名字+八字用神

**分析逻辑：**
1. 拆解名字每个字的五行属性（康熙字典笔画法 / 字义法）
2. 判断是否补到用神
3. 三才五格（若用户要求）
4. 音律、寓意评估

**输出：** 名字评分 + 补救建议

### 流年流月运势（自动标注）

**触发：** 用户输入出生信息 + "今年运势"/"本月运势"

**计算逻辑（使用 iztro-py）：**
1. 调用 `chart.horoscope(solar_date, time_index)` 获取流年盘
2. `horoscope.yearly` = 流年信息（命宫/四化）
3. `horoscope.monthly` = 流月信息
4. `horoscope.daily` = 流日信息（可选）

**输出：** 当年/当月运势要点，标注吉凶月份

---

## 报告模板

### 现代风格（默认）
- 主色：深蓝 `#1a1a2e`，暖橙 `#e8a87c`
- 背景：米白 `#f5f0eb`
- 适合：年轻人、初次接触命理者

### 古籍风格（`template='ancient'`）
- 背景：宣纸色 `#f5f0d8`，纹理用CSS `background-image: url(ancient-paper.png)`
- 主色：墨色 `#1a1a1a`，印泥红 `#c41e1e`
- 字体：楷体 / Noto Serif SC
- 适合：命理爱好者、传统文化从业者

---

## 重要提醒

- **不要**在报告中过度渲染凶兆，命理是趋势而非定数
- **必须**在报告末尾加「仅供参考」声明
- 生成PDF后，同时保留HTML版本（用户可能想修改）

---

## 参考资料

- `references/fortune-core.md`：六十甲子表、五虎遁、五鼠遁、节气表
- `references/wuxing-tables.md`：五行生克、十神表、用神取法
- `references/ancient-template.css`：古籍风格CSS模板
- 倪师天纪知识库（IMA）：`search_knowledge(kb_id="7437476276757292", query="紫薇斗数")`
- 风水大全（IMA）：`search_knowledge(kb_id="7393543547018928", query="八字 用神")`
