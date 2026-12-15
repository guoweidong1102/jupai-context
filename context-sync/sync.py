#!/usr/bin/env python3
"""Generate a safe context manifest and optionally trigger Coze."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SENSITIVE = re.compile(
    r"(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|private[_-]?key|"
    r"webhook|bearer\s+[A-Za-z0-9._~-]{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)",
    re.I,
)
ALLOWED = {"01-product", "02-business", "03-architecture", "04-database", "05-openspec", "06-codex", "07-coze"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}, text
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values, text[end + 5 :]


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def collect(root: Path) -> tuple[list[dict[str, object]], list[str]]:
    records: list[dict[str, object]] = []
    errors: list[str] = []
    for path in sorted(root.glob("**/*.md")):
        if not set(path.relative_to(root).parts) & ALLOWED:
            continue
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        if meta.get("sync_to_coze") != "true":
            continue
        if meta.get("status") != "approved":
            errors.append(f"{path}: sync_to_coze=true 但 status 不是 approved")
            continue
        if SENSITIVE.search(raw):
            errors.append(f"{path}: 检测到疑似凭证字段或敏感内容")
            continue
        identifier = meta.get("id")
        if not identifier:
            errors.append(f"{path}: 缺少 id")
            continue
        records.append({
            "id": identifier,
            "title": meta.get("title", path.stem),
            "type": meta.get("type", "unknown"),
            "version": meta.get("version", "1"),
            "source": str(path.relative_to(root)),
            "sha256": digest(raw),
            "summary": " ".join(body.split())[:500],
        })
    return records, errors


def send_webhook(records: list[dict[str, object]]) -> None:
    url = os.environ["COZE_TRIGGER_URL"]
    token = os.environ["COZE_TRIGGER_TOKEN"]
    payload = json.dumps({"event": "context.updated", "documents": records}).encode()
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        if response.status < 200 or response.status >= 300:
            raise RuntimeError(f"Coze webhook HTTP {response.status}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).parents[1])
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    records, errors = collect(args.root.resolve())
    result = {"generated_at": datetime.now(timezone.utc).isoformat(), "documents": records, "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        return 2
    if args.send:
        if not os.environ.get("COZE_TRIGGER_URL") or not os.environ.get("COZE_TRIGGER_TOKEN"):
            raise SystemExit("--send 需要 COZE_TRIGGER_URL 和 COZE_TRIGGER_TOKEN")
        send_webhook(records)
        print("Coze webhook accepted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
