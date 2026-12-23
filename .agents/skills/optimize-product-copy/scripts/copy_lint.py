#!/usr/bin/env python3
"""Flag candidate product-copy issues without automatically rewriting copy.

Supports UTF-8 text, Markdown, CSV, and JSON. Findings are heuristic candidates,
not confirmed defects and not a quality score.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class Record:
    record_id: str
    location: str
    text: str


@dataclass(frozen=True)
class Finding:
    record_id: str
    location: str
    priority: str
    rule_id: str
    issue: str
    text: str
    review_hint: str


RULES = (
    {
        "rule_id": "CTA-GENERIC",
        "priority": "P2",
        "issue": "按钮或行动文案可能无法独立说明动作与结果",
        "pattern": re.compile(r"^\s*(确定|提交|好的|立即开始|马上开始|开始|了解更多|更多|点击这里)\s*[。！!]?\s*$"),
        "review_hint": "结合控件和点击结果，检查是否需要改为“动作＋对象＋必要承诺”。",
    },
    {
        "rule_id": "ERROR-GENERIC",
        "priority": "P1",
        "issue": "错误或失败提示可能缺少具体原因和恢复方法",
        "pattern": re.compile(r"^\s*(发生错误|出错了|未知错误|系统异常|操作失败|请求失败|无效输入|错误|失败)([，,。！!].*)?\s*$"),
        "review_hint": "检查是否说明发生了什么、输入是否保留，以及如何修复或选择替代路径。",
    },
    {
        "rule_id": "EMPTY-GENERIC",
        "priority": "P2",
        "issue": "空状态可能没有区分空的原因，也没有提供下一步",
        "pattern": re.compile(r"^\s*(暂无数据|无数据|暂无内容|空空如也|这里什么都没有)\s*[。！!]?\s*$"),
        "review_hint": "区分首次无数据、筛选／搜索无结果、无权限和加载失败，再提供对应行动。",
    },
    {
        "rule_id": "BLAME-LANGUAGE",
        "priority": "P2",
        "issue": "措辞可能把系统或流程问题归咎于用户",
        "pattern": re.compile(r"非法|无效操作|错误操作|您输入错误|你输入错误|你不应|您不应"),
        "review_hint": "改用中性、具体的字段或状态说明，并给出可执行修复方法。",
    },
    {
        "rule_id": "LINK-NONDESCRIPTIVE",
        "priority": "P2",
        "issue": "链接可能缺乏可描述的目的地",
        "pattern": re.compile(r"点击这里|单击这里|点这里|更多详情"),
        "review_hint": "检查链接能否表达目标或动作，例如“查看计费规则”“下载错误日志”。",
    },
    {
        "rule_id": "VALUE-VAGUE",
        "priority": "P2",
        "issue": "价值表达可能抽象，缺少产品、受众、任务或机制",
        "pattern": re.compile(r"赋能|新范式|重塑(?:未来|生产力|工作方式)|一站式.{0,8}平台|智能化.{0,8}平台"),
        "review_hint": "核对能否用具体受众、用户任务、结果和产品机制替代口号。",
    },
    {
        "rule_id": "CONFIRMAT-SHAMING",
        "priority": "P1",
        "issue": "拒绝选项可能使用羞辱或操纵式表达",
        "pattern": re.compile(r"不[，,]\s*我(?:不需要|不想|宁愿)|不需要(?:优惠|省钱|节省成本)"),
        "review_hint": "使用中性拒绝选项，不以羞辱用户换取接受率。",
    },
    {
        "rule_id": "URGENCY-VERIFY",
        "priority": "P2",
        "issue": "紧迫感表达需要核验真实性和适用条件",
        "pattern": re.compile(r"最后一天|仅剩\s*\d+|马上结束|倒计时|错过不再"),
        "review_hint": "确认期限、库存或稀缺性真实；无法证实时移除或改为客观条件。",
    },
)


def read_records(path: Path) -> list[Record]:
    suffix = path.suffix.lower()
    if suffix in {".md", ".markdown", ".txt"}:
        return records_from_lines(path.read_text(encoding="utf-8-sig").splitlines())
    if suffix == ".csv":
        return records_from_csv(path)
    if suffix == ".json":
        return records_from_json(path)
    raise ValueError("仅支持 .txt、.md、.markdown、.csv 和 .json 文件。")


def records_from_lines(lines: Iterable[str]) -> list[Record]:
    records: list[Record] = []
    in_fence = False
    for line_number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        text = line.strip()
        if in_fence or not text:
            continue
        records.append(Record(f"L{line_number}", f"第 {line_number} 行", text))
    return records


def records_from_csv(path: Path) -> list[Record]:
    records: list[Record] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        return records
    headers = [cell.strip() or f"列 {index + 1}" for index, cell in enumerate(rows[0])]
    for row_index, row in enumerate(rows[1:], 2):
        for column_index, cell in enumerate(row, 1):
            text = cell.strip()
            if not text:
                continue
            header = headers[column_index - 1] if column_index <= len(headers) else f"列 {column_index}"
            records.append(Record(
                f"R{row_index}C{column_index}",
                f"第 {row_index} 行／{header}",
                text,
            ))
    return records


def records_from_json(path: Path) -> list[Record]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    records: list[Record] = []

    def walk(value: Any, json_path: str) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                walk(child, f"{json_path}.{key}" if json_path else str(key))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{json_path}[{index}]")
        elif isinstance(value, str) and value.strip():
            record_id = f"J{len(records) + 1}"
            records.append(Record(record_id, json_path or "$", value.strip()))

    walk(data, "")
    return records


def load_terms(path: Path | None) -> dict[str, list[str]]:
    if path is None:
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("术语文件必须是 JSON 对象，如 {\"账号\": [\"帐号\"]}。")
    terms: dict[str, list[str]] = {}
    for preferred, avoided in data.items():
        if not isinstance(preferred, str) or not isinstance(avoided, list) or not all(isinstance(x, str) for x in avoided):
            raise ValueError("每个术语都应对应弃用词字符串数组。")
        terms[preferred] = avoided
    return terms


def lint(records: Iterable[Record], terms: dict[str, list[str]]) -> list[Finding]:
    findings: list[Finding] = []
    for record in records:
        for rule in RULES:
            if rule["pattern"].search(record.text):
                findings.append(Finding(
                    record.record_id,
                    record.location,
                    rule["priority"],
                    rule["rule_id"],
                    rule["issue"],
                    record.text,
                    rule["review_hint"],
                ))
        if "placeholder" in record.location.lower():
            findings.append(Finding(
                record.record_id,
                record.location,
                "P2",
                "PLACEHOLDER-VERIFY",
                "Placeholder 内容需要确认没有替代持久标签或承载关键要求",
                record.text,
                "检查输入前后是否仍有可见标签，格式和关键条件是否另有说明。",
            ))
        for preferred, avoided_terms in terms.items():
            for avoided in avoided_terms:
                if avoided and avoided in record.text:
                    findings.append(Finding(
                        record.record_id,
                        record.location,
                        "P2",
                        "TERM-CONSISTENCY",
                        f"发现弃用术语“{avoided}”，首选术语为“{preferred}”",
                        record.text,
                        "结合语境确认是否应统一；不要替换专有名称、引文或不同概念。",
                    ))
    return findings


def markdown_escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", "<br>")


def render_markdown(input_path: Path, records: list[Record], findings: list[Finding]) -> str:
    counts = {priority: sum(item.priority == priority for item in findings) for priority in ("P0", "P1", "P2", "P3")}
    lines = [
        "# 文案候选问题初筛",
        "",
        f"- 输入：`{input_path}`",
        f"- 扫描文本：{len(records)} 条",
        f"- 候选问题：{len(findings)} 条（P1：{counts['P1']}；P2：{counts['P2']}）",
        "- 说明：规则命中只是人工审查起点，不是确定错误，也不构成文案质量评分。",
        "",
    ]
    if not findings:
        lines.extend(["未命中内置候选规则。仍需结合用户任务、业务事实、界面状态和异常流程进行人工审查。", ""])
        return "\n".join(lines)
    lines.extend([
        "| ID | 位置 | 优先级 | 规则 | 候选问题 | 原文 | 人工复核建议 |",
        "|---|---|---|---|---|---|---|",
    ])
    for item in findings:
        lines.append("| " + " | ".join(markdown_escape(value) for value in (
            item.record_id,
            item.location,
            item.priority,
            item.rule_id,
            item.issue,
            item.text,
            item.review_hint,
        )) + " |")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="初筛软件产品文案候选问题；不自动改写，不计算质量总分。",
        epilog="术语文件格式：{\"账号\": [\"帐号\"], \"创建\": [\"新建\"]}",
    )
    parser.add_argument("input", type=Path, help="UTF-8 的 TXT、Markdown、CSV 或 JSON 文件")
    parser.add_argument("--terms", type=Path, help="可选：首选术语到弃用词数组的 JSON 映射")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="输出格式")
    parser.add_argument("--output", type=Path, help="输出文件；省略时打印到标准输出")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if not args.input.is_file():
            raise ValueError(f"输入文件不存在：{args.input}")
        records = read_records(args.input)
        terms = load_terms(args.terms)
        findings = lint(records, terms)
        if args.format == "json":
            payload = {
                "input": str(args.input),
                "record_count": len(records),
                "finding_count": len(findings),
                "notice": "候选问题仅供人工复核，不是确定错误或质量评分。",
                "findings": [asdict(item) for item in findings],
            }
            output = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        else:
            output = render_markdown(args.input, records, findings)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return 0
    except (OSError, ValueError, json.JSONDecodeError, csv.Error) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
