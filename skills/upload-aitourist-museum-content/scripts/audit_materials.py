#!/usr/bin/env python3
"""Audit museum upload folders before touching the online-guide backend."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


EXHIBIT_RE = re.compile(r"^(\d{1,4})_(.+)$")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}
SKIP_TOKENS = ("备份", "待确认", "暂不上传")
ONE_MIB = 1024 * 1024


def natural_key(value: str) -> list[Any]:
    return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", value)]


def visible_dirs(path: Path) -> list[Path]:
    return sorted(
        (item for item in path.iterdir() if item.is_dir() and not item.name.startswith(".")),
        key=lambda item: natural_key(item.name),
    )


def should_skip(path: Path, include_skipped: bool) -> bool:
    if include_skipped:
        return False
    return any(token in part for part in path.parts for token in SKIP_TOKENS)


def looks_like_museum(path: Path) -> bool:
    try:
        for hall in visible_dirs(path):
            if hall.name == "简介":
                return True
            for child in visible_dirs(hall):
                if child.name == "简介" or EXHIBIT_RE.match(child.name):
                    return True
    except PermissionError:
        return False
    return False


def discover_museums(root: Path, include_skipped: bool) -> list[Path]:
    candidates: list[Path] = []
    if looks_like_museum(root) and not should_skip(root, include_skipped):
        return [root]
    for path in root.rglob("*"):
        if not path.is_dir() or path.name.startswith(".") or should_skip(path, include_skipped):
            continue
        if looks_like_museum(path):
            candidates.append(path)
    candidate_set = set(candidates)
    return sorted(
        (path for path in candidates if not any(parent in candidate_set for parent in path.parents)),
        key=lambda item: natural_key(str(item)),
    )


def find_text(folder: Path, allow_plain: bool) -> tuple[str | None, list[dict[str, str]]]:
    texts = sorted(folder.rglob("*.txt"), key=lambda item: natural_key(str(item)))
    optimized = [item for item in texts if "优化版" in item.name]
    issues: list[dict[str, str]] = []
    if len(optimized) == 1:
        return str(optimized[0]), issues
    if len(optimized) > 1:
        issues.append({"level": "error", "code": "multiple_optimized_texts", "detail": "发现多个优化版讲解词"})
        return None, issues
    if not texts:
        issues.append({"level": "error", "code": "missing_narration", "detail": "缺少讲解词文本"})
        return None, issues
    if allow_plain and len(texts) == 1:
        issues.append({"level": "warning", "code": "plain_text_fallback", "detail": "未找到优化版，已允许使用普通讲解词"})
        return str(texts[0]), issues
    if allow_plain:
        issues.append({"level": "error", "code": "multiple_plain_texts", "detail": "存在多个普通文本，无法自动选择"})
        return None, issues
    issues.append({"level": "error", "code": "missing_optimized_text", "detail": "未找到优化版讲解词；未授权普通版回退"})
    return None, issues


def find_images(folder: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    image_root = folder / "图片"
    search_root = image_root if image_root.is_dir() else folder
    images = sorted(
        (item for item in search_root.rglob("*") if item.is_file() and item.suffix.casefold() in IMAGE_SUFFIXES),
        key=lambda item: natural_key(str(item)),
    )
    issues: list[dict[str, str]] = []
    rows = [{"path": str(item), "bytes": item.stat().st_size, "over_1_mib": item.stat().st_size > ONE_MIB} for item in images]
    if not images:
        issues.append({"level": "error", "code": "missing_image", "detail": "缺少 PNG/JPG/JPEG 图片"})
    if len(images) > 1:
        issues.append({"level": "warning", "code": "multiple_images", "detail": "存在多张图片，需确认主图"})
    for item in rows:
        if item["over_1_mib"]:
            issues.append({"level": "error", "code": "image_over_1_mib", "detail": f"图片超过 1 MiB: {item['path']}"})
    return rows, issues


def audit_museum(museum: Path, allow_plain: bool) -> dict[str, Any]:
    exhibits: list[dict[str, Any]] = []
    introductions: list[dict[str, Any]] = []
    museum_issues: list[dict[str, str]] = []

    hall_dirs = visible_dirs(museum)
    for hall in hall_dirs:
        if hall.name == "简介":
            text, text_issues = find_text(hall, allow_plain)
            images, image_issues = find_images(hall)
            introductions.append({"hall": museum.name, "path": str(hall), "text": text, "images": images, "issues": text_issues + image_issues})
            continue
        for child in visible_dirs(hall):
            if child.name == "简介":
                text, text_issues = find_text(child, allow_plain)
                images, image_issues = find_images(child)
                introductions.append({"hall": hall.name, "path": str(child), "text": text, "images": images, "issues": text_issues + image_issues})
                continue
            match = EXHIBIT_RE.match(child.name)
            if not match:
                continue
            narration, narration_issues = find_text(child, allow_plain)
            images, image_issues = find_images(child)
            exhibits.append(
                {
                    "museum": museum.name,
                    "source_hall": hall.name,
                    "backend_hall": museum.name if hall.name == "未标注展厅" else hall.name,
                    "source_index": int(match.group(1)),
                    "name": match.group(2).strip(),
                    "path": str(child),
                    "narration": narration,
                    "images": images,
                    "issues": narration_issues + image_issues,
                }
            )

    exhibits.sort(key=lambda item: (natural_key(item["source_hall"]), item["source_index"], natural_key(item["name"])))
    for index, exhibit in enumerate(exhibits, 1):
        exhibit["proposed_code"] = f"{index:04d}"

    source_indexes = [item["source_index"] for item in exhibits]
    duplicate_indexes = sorted({value for value in source_indexes if source_indexes.count(value) > 1})
    if duplicate_indexes:
        museum_issues.append(
            {
                "level": "warning",
                "code": "duplicate_source_indexes",
                "detail": "源文件夹编号重复，上传前确认全馆排序: " + ", ".join(f"{value:03d}" for value in duplicate_indexes),
            }
        )
    names = [item["name"] for item in exhibits]
    duplicate_names = sorted({value for value in names if names.count(value) > 1}, key=natural_key)
    if duplicate_names:
        museum_issues.append(
            {"level": "warning", "code": "duplicate_exhibit_names", "detail": "展品名称重复: " + "、".join(duplicate_names)}
        )
    if not introductions:
        museum_issues.append({"level": "error", "code": "missing_museum_introduction", "detail": "未发现简介目录"})
    if not exhibits:
        museum_issues.append({"level": "error", "code": "missing_exhibits", "detail": "未发现编号_名称格式的展品目录"})

    return {
        "museum": museum.name,
        "path": str(museum),
        "halls": sorted({item["backend_hall"] for item in exhibits}, key=natural_key),
        "introductions": introductions,
        "exhibits": exhibits,
        "issues": museum_issues,
    }


def all_issues(report: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for museum in report["museums"]:
        issues.extend(museum["issues"])
        for intro in museum["introductions"]:
            issues.extend(intro["issues"])
        for exhibit in museum["exhibits"]:
            issues.extend(exhibit["issues"])
    return issues


def print_text(report: dict[str, Any]) -> None:
    print(f"素材根目录: {report['root']}")
    print(f"发现博物馆: {len(report['museums'])}")
    for museum in report["museums"]:
        print(f"\n[{museum['museum']}] 展厅 {len(museum['halls'])} / 展品 {len(museum['exhibits'])} / 简介 {len(museum['introductions'])}")
        for exhibit in museum["exhibits"]:
            image = exhibit["images"][0]["path"] if len(exhibit["images"]) == 1 else f"{len(exhibit['images'])} 张"
            narration = exhibit["narration"] or "缺失"
            print(f"  {exhibit['proposed_code']}  {exhibit['backend_hall']}  {exhibit['name']}")
            print(f"    讲解词: {narration}")
            print(f"    图片: {image}")
            for issue in exhibit["issues"]:
                print(f"    {issue['level'].upper()}: {issue['detail']}")
        for issue in museum["issues"]:
            print(f"  {issue['level'].upper()}: {issue['detail']}")
    issues = all_issues(report)
    print(f"\n汇总: error={sum(i['level'] == 'error' for i in issues)}, warning={sum(i['level'] == 'warning' for i in issues)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="清点小苏伴你游博物馆上传素材")
    parser.add_argument("root", type=Path, help="单个博物馆、地区目录或整理完成根目录")
    parser.add_argument("--allow-plain", action="store_true", help="缺少优化版时允许使用唯一的普通讲解词")
    parser.add_argument("--include-skipped", action="store_true", help="包含名称带备份、待确认或暂不上传的目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    root = args.root.expanduser().resolve()
    if not root.is_dir():
        print(f"错误: 目录不存在: {root}", file=sys.stderr)
        return 2

    museums = discover_museums(root, args.include_skipped)
    report = {
        "root": str(root),
        "museums": [audit_museum(museum, args.allow_plain) for museum in museums],
    }
    if not museums:
        report["discovery_error"] = "未发现博物馆目录"

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_text(report)

    errors = [issue for issue in all_issues(report) if issue["level"] == "error"]
    return 2 if not museums or errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
