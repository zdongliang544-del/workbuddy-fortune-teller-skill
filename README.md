# Fortune Teller — 多流派命理分析报告生成器

[![WorkBuddy Skill](https://img.shields.io/badge/WorkBuddy-Skill-blue?logo=python&logoColor=white)](https://www.workbuddy.ai)
[![License](https://img.shields.io/badge/license-MIT-green)]()
[![GitHub](https://img.shields.io/github/stars/zdongliang544-del/workbuddy-fortune-teller-skill?style=social)](https://github.com/zdongliang544-del/workbuddy-fortune-teller-skill)

WorkBuddy AI 命理分析 Skill —— 输入生辰八字，AI 手算排盘，融合**六大多流派**分析，输出精美 HTML/PDF 报告。

---

## 目录

- [功能特性](#功能特性)
- [支持流派](#支持流派)
- [安装方法](#安装方法)
- [使用方法](#使用方法)
- [报告示例](#报告示例)
- [文件结构](#文件结构)
- [注意事项](#注意事项)
- [开源协议](#开源协议)

---

## 功能特性

| 功能 | 说明 |
|------|------|
| **八字排盘** | AI 手算四柱（年/月/日/时），支持真太阳时校正 |
| **六派合参** | 子平/滴天髓/穷通宝鉴/神煞/盲派/紫薇斗数，取交集结论 |
| **五行补救方案** | 穿戴/居住/饮食/作息/教育方向，系统化建议 |
| **HTML报告** | 精美排版，深蓝+暖橙风格，支持移动端 |
| **PDF输出** | HTML转PDF，适合分享打印 |
| **名字补救** | 大名已定时的小名/穿戴补救方案 |

---

## 支持流派

### 子平正宗派
以日主强弱定用神，论格局（正格/变格/从格）。最主流、最系统的八字分析法。

### 滴天髓派
重「气」的流通，不拘泥身强身弱，看全局气势走向。明代国师刘伯温传承。

### 穷通宝鉴派（调候派）
以月令节气为第一优先级，专看调候用神。此书为清代余春台编撰，是八字调候的权威。

### 神煞派
专看文昌/桃花/天乙贵人/驿马/空亡等神煞组合，不问五行生克，直取象意。

### 盲派
盲人说命传承，专看干支组合的「象」，口诀直断，不绕弯子。

### 紫薇斗数
安星诀排十二宫，生年四化落宫分析。融合三合派与四化飞星派。

> 💡 **各流派共同认定的结论，可信度最高。** 若各派说法矛盾，以调候派（穷通宝鉴）为第一优先级。

---

## 安装方法

### 前提条件
- WorkBuddy AI 客户端（[下载地址](https://www.workbuddy.ai)）
- 或支持 Skill 的 AI 客户端

### 方式一：WorkBuddy 一键安装（推荐）
在 WorkBuddy 对话中输入：
```
安装 skill，名称：fortune-teller
```

### 方式二：手动安装
```bash
# 克隆到 WorkBuddy skills 目录
git clone https://github.com/zdongliang544-del/workbuddy-fortune-teller-skill.git \
  ~/.workbuddy/skills/fortune-teller
```

### 依赖（PDF输出可选）
```bash
# HTML转PDF（二选一）
brew install wkhtmltopdf
# 或
pip install weasyprint
```

---

## 使用方法

### 在 WorkBuddy 中使用

直接对话，Skill 会自动触发：

```
我的宝宝出生于2025年3月15日08:30，男，北京，帮我排盘并生成报告。
```

Skill 会依次完成：
1. 解析出生信息（真太阳时校正 + 农历转换）
2. 八字排盘（AI手算）
3. 六大多流派分析
4. 生成精美HTML报告
5. （可选）转PDF

### 独立运行（无WorkBuddy）

```bash
# 使用报告生成脚本（示例参数，需替换为实际排盘结果）
python3 scripts/fortune-report-generator.py \
  --name "示例姓名" \
  --gender "男" \
  --solar "2025年3月15日" \
  --time "08:30" \
  --city "北京" \
  --bazi "乙巳,己卯,癸未,丙辰" \
  --day_master "癸水" \
  --wuxing "木:旺,火:偏旺,土:中和,金:弱,水:偏弱" \
  --conclusion "聪明稳重,需补金水,学业运佳"
```


输出：`示例姓名-fortune-report.html`，用浏览器打开或打印为PDF。

---

## 报告示例

生成的报告包含以下章节：

```
示例姓名 · 命理分析报告
├── 核心结论（各流派共同认定）
├── 八字排盘（四柱 + 五行分布）
├── 紫薇斗数要点（命宫/身宫/四化）
├── 关键注意点（五行补救 / 性格引导）
├── 培养方向建议（适合方向 ✅ / 需留意领域 ⚠）
├── 名字补救（若提供名字）
└── 大运走势（0-60岁关键节点）
```

**报告风格：** 深蓝Hero区 + 暖橙强调色 + 米白背景，移动端适配。

---

## 文件结构

```
fortune-teller/
├── SKILL.md                      # Skill主文件（WorkBuddy加载入口）
├── references/
│   ├── fortune-core.md           # 六十甲子表/五虎遁/五鼠遁/节气表/紫薇安星速查
│   └── wuxing-tables.md        # 五行生克/十神表/用神取法/神煞速查
├── scripts/
│   └── fortune-report-generator.py  # HTML报告生成脚本
└── README.md                    # 本文件
```

---

## 准确度说明

| 项目 | 准确度 | 说明 |
|------|--------|------|
| 年柱/月柱 | ✅ 高 | 以立春/节气为界，规则明确 |
| 日柱 | ⚠️ 建议核对 | 可用 `lunarcalendar` 库精确计算 |
| 时柱 | ✅ 高 | 五鼠遁，规则明确 |
| 五行分布 | ✅ 高 | 天干+地支本气+藏干，固定算法 |
| 紫薇安星 | ⚠️ 建议核对 | 安星诀复杂，推荐用「文墨天机」APP核对 |
| 流派分析 | ✅ 高 | 基于经典命理文献和倪师天纪传承 |

> ⚠️ **重要：** 本Skill为AI手算排盘，关键决策前请用专业排盘软件（文墨天机/论八字）核对星曜落宫。

---

## 参考资料

本Skill的知识基础来源于：

- **倪海厦 天纪系列** —— 紫薇斗数、八字精解（[IMA知识库订阅](https://ima.qq.com)）
- **《穷通宝鉴》** —— 调候用神权威
- **《滴天髓》** —— 气势流通论
- **《神峰通考》** —— 格局与神煞
- **盲派口诀传承** —— 干支取象直断法

---

## 注意事项

1. **命理是趋势，不是定数。** 报告结论仅供参考，个人的发展取决于教育、环境与自身努力。
2. **不要过度解读凶兆。** 所有「忌」「煞」都是能量分布的描述，不是命运的判决。
3. **名字补救效果有限。** 最根本的补救是教育方向和日常习惯，名字只是辅助。
4. **不同流派结论可能不同。** 取各流派**共同认定**的部分，可信度最高。

---

## 开源协议

MIT License —— 自由使用、修改、分发。

---

## 作者

**张栋良（Seven）** · 腾讯平台部产品经理 · AI命理爱好者

- GitHub: [@zdongliang544-del](https://github.com/zdongliang544-del)
- WorkBuddy: [workbuddy.ai](https://www.workbuddy.ai)

---

## Changelog

| 版本 | 日期 | 说明 |
|------|------|------|
| v1.0 | 2026-06-22 | 初始版本，支持六大多流派分析 + HTML报告生成 |

---

*如有问题或建议，欢迎提 Issue 或 PR。*
