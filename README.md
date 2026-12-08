# 全球植物识别库

按阶段整理世界各地植物的识别特征：看叶、看花、看果，并分清容易混淆的相似种。范围不只中国，覆盖全球，一个阶段一个阶段地迭代补充。

**网页是这个项目的核心展示方式：<https://bluesky-rgb.github.io/plant-id-db/>**

所有数据最终都通过网页呈现；JSON 是数据源，CSV 由脚本生成，可以直接用表格软件打开。

## 现状

- 已收录：322 种。第1阶段“全球明星植物”32 种；第2阶段“中国常见行道树与园林植物”40 种；第3阶段“常见野花与杂草”50 种；第4阶段“有毒植物与易混淆植物”30 种，毒性逐种附来源；第5阶段“东亚与东南亚”40 种；第6阶段“欧洲与地中海”40 种；第7阶段“北美洲与南美洲”50 种；第8阶段“非洲与大洋洲”40 种。均已对照 POWO 核对学名和科；紫藤、益母草、白茅、鳢肠 4 种的原产地仍标为“待核实”
- 规划：共 9 个阶段、约 360 种，详见网页“进展与规划”或 `docs/roadmap.md`

## 目录

| 路径 | 内容 |
| --- | --- |
| `data/plants.json` | 植物档案（每种植物一条） |
| `data/roadmap.json` | 阶段划分、目标数量和任务清单 |
| `data/plants.csv` | 由脚本生成的表格版本 |
| `web/template.html` | 网页模板 |
| `site/index.html` | 由脚本生成的网页，部署到 GitHub Pages（不提交） |
| `docs/data-standards.md` | 字段说明与核实规则 |
| `docs/roadmap.md` | 进展与规划（脚本自动生成） |
| `scripts/build.py` | 校验数据并生成网页、CSV 和规划文档 |

## 更新数据

1. 编辑 `data/plants.json`（新增条目时编号顺延，阶段填 `roadmap.json` 里的编号）
2. 运行 `python3 scripts/build.py`，脚本会检查必填字段、编号、大洲、危险程度和来源
3. 提交并推送到 `main`，GitHub Actions 会自动重新部署网页

## 首次部署

在仓库的 Settings → Pages 里，把 Source 设为 **GitHub Actions**。
