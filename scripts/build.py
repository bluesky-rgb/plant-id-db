#!/usr/bin/env python3
"""校验植物数据，生成网页 site/index.html、表格 data/plants.csv 和 docs/roadmap.md。"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

FIELDS = [
    ("id", "编号"), ("name_zh", "中文名"), ("name_sci", "学名"), ("family", "科"),
    ("continents", "大洲"), ("distribution", "分布区域"), ("life_form", "生活型"),
    ("key_features", "关键识别特征"), ("leaf", "叶"), ("flower", "花"),
    ("fruit", "果实/种子"), ("confusables", "易混淆种"), ("caution", "毒性/注意"),
    ("danger", "危险程度"), ("phase", "阶段"), ("status", "核实状态"),
]
CONTINENTS = {"亚洲", "欧洲", "非洲", "北美洲", "南美洲", "大洋洲"}
DANGER = {"无", "注意", "有毒", "剧毒"}
STATUS = {"待核实", "已核实"}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def validate(plants, roadmap):
    errors = []
    phase_ids = {p["id"] for p in roadmap["phases"]}
    seen = set()
    for i, p in enumerate(plants):
        tag = p.get("id", f"第{i + 1}条")
        for key, label in FIELDS:
            if key not in p or p[key] in ("", None, []):
                errors.append(f"{tag}: 缺少字段 {key}（{label}）")
        if not re.fullmatch(r"P\d{3,}", p.get("id", "")):
            errors.append(f"{tag}: 编号格式应为 P001")
        if p.get("id") in seen:
            errors.append(f"{tag}: 编号重复")
        seen.add(p.get("id"))
        bad = set(p.get("continents", [])) - CONTINENTS
        if bad:
            errors.append(f"{tag}: 未知大洲 {bad}")
        if p.get("danger") not in DANGER:
            errors.append(f"{tag}: 危险程度应为 {DANGER}")
        if p.get("status") not in STATUS:
            errors.append(f"{tag}: 核实状态应为 {STATUS}")
        if p.get("status") == "已核实" and not p.get("sources"):
            errors.append(f"{tag}: 已核实的条目必须填写 sources")
        if p.get("phase") not in phase_ids:
            errors.append(f"{tag}: 阶段 {p.get('phase')} 不在 roadmap.json 中")
    return errors


def write_csv(plants):
    with open(DATA / "plants.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow([label for _, label in FIELDS] + ["来源", "核实备注"])
        for p in plants:
            row = ["、".join(p[k]) if isinstance(p[k], list) else p[k] for k, _ in FIELDS]
            row.append("；".join(p.get("sources", [])))
            row.append(p.get("notes", ""))
            w.writerow(row)


def write_roadmap_md(plants, roadmap):
    lines = ["# 进展与规划", "", f"更新日期：{roadmap['updated']}（由 scripts/build.py 自动生成）", ""]
    verified = sum(p["status"] == "已核实" for p in plants)
    lines += [f"已收录 **{len(plants)}** 种植物，其中已核实 {verified} 种。", ""]
    lines += ["| 阶段 | 目标 | 计划数 | 已收录 | 状态 |", "| --- | --- | --- | --- | --- |"]
    for ph in roadmap["phases"]:
        n = sum(p["phase"] == ph["id"] for p in plants) if ph.get("target") else "—"
        lines.append(f"| {ph['name']} | {ph['goal']} | {ph.get('target', '—')} | {n} | {ph['status']} |")
    for ph in roadmap["phases"]:
        if ph["tasks"]:
            lines += ["", f"## {ph['name']}", ""]
            lines += [f"- [{'x' if done else ' '}] {t}" for t, done in ph["tasks"]]
    (ROOT / "docs" / "roadmap.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_site(plants, roadmap):
    template = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps({"plants": plants, "roadmap": roadmap}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(template.replace("/*__DATA__*/null", payload), encoding="utf-8")


def main():
    plants = load("plants.json")
    roadmap = load("roadmap.json")
    errors = validate(plants, roadmap)
    if errors:
        print("数据校验未通过：", *errors, sep="\n  ")
        sys.exit(1)
    write_csv(plants)
    write_roadmap_md(plants, roadmap)
    write_site(plants, roadmap)
    print(f"完成：{len(plants)} 种植物，已生成 site/index.html、data/plants.csv、docs/roadmap.md")


if __name__ == "__main__":
    main()
