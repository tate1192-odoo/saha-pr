#!/usr/bin/env python3
"""CHANGELOG.md sürüm tablosu ve sürüm kaydı denetimi.

Ne yapar:
  --check  (varsayılan) CHANGELOG.md'deki "Güncel modül sürümleri" tablosunu
           manifestlerden üretilen içerikle karşılaştırır ve her modülün
           manifest sürümünün CHANGELOG'daki EN SON başlığındaki sürümle aynı
           olduğunu doğrular. Hata varsa 1 ile çıkar (CI kapısı).
  --write  tabloyu manifestlerden yeniden üretip CHANGELOG.md'ye yazar.

Sürüm numarası her modülün kendi __manifest__.py dosyasının sahibidir; tablo ve
başlıklar onu takip etmek zorundadır. Tablo elle güncellendiği için bir kez
(2026-10-11) donmuş, 19 satır manifestle uyuşmaz hale gelmişti; bu script
kaymayı CI'da durdurur.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

SECTION = "Güncel modül sürümleri"
TABLE_HEADER = ["| Modül | Sürüm | Lisans | Manifest adı |", "|---|---|---|---|"]
HEADER_RE = re.compile(r"^## \[(?P<inner>[^\]]+)\]\s*—\s*(?P<date>\d{4}-\d{2}-\d{2})")
PART_RE = re.compile(
    r"^\s*(?P<module>[a-z][a-z0-9_]*)\s*:\s*(?P<version>\d+(?:\.\d+)+)\s*$"
)


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_manifests(root: Path) -> dict[str, dict[str, str]]:
    manifests = {}
    for manifest in sorted(root.glob("*/__manifest__.py")):
        data = ast.literal_eval(manifest.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not data.get("version"):
            raise SystemExit(f"{manifest}: sürümü olmayan/okunamayan manifest")
        manifests[manifest.parent.name] = {
            "version": str(data["version"]),
            "license": str(data.get("license") or "—"),
            "name": str(data.get("name") or "—"),
        }
    return manifests


def render_table(manifests: dict[str, dict[str, str]]) -> list[str]:
    lines = [f"## {SECTION}", ""]
    lines += TABLE_HEADER
    for module in sorted(manifests):
        meta = manifests[module]
        lines.append(
            f"| `{module}` | `{meta['version']}` | {meta['license']} | {meta['name']} |"
        )
    return lines


def find_section(lines: list[str], title: str) -> tuple[int, int] | None:
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == f"## {title}":
            start = idx
            break
    if start is None:
        return None
    end = len(lines)
    for idx in range(start + 1, len(lines)):
        if lines[idx].startswith("## "):
            end = idx
            break
    return start, end


def parse_table_rows(section_lines: list[str]) -> dict[str, str]:
    rows = {}
    for line in section_lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 4 or not cells[0].startswith("`"):
            continue
        rows[cells[0].strip("`")] = cells[1].strip("`")
    return rows


def latest_versions(text: str) -> dict[str, str]:
    """Modül başına CHANGELOG'daki ilk (en yeni) sürüm başlığı."""
    latest: dict[str, str] = {}
    for line in text.splitlines():
        if not line.startswith("## ["):
            continue
        match = HEADER_RE.match(line)
        if not match:
            continue
        for part in re.split(r"[·/]", match.group("inner")):
            part_match = PART_RE.match(part)
            if part_match and part_match.group("module") not in latest:
                latest[part_match.group("module")] = part_match.group("version")
    return latest


def check(root: Path) -> list[str]:
    changelog = root / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8")
    lines = text.splitlines()
    manifests = load_manifests(root)
    errors: list[str] = []

    expected = render_table(manifests)
    section = find_section(lines, SECTION)
    if section is None:
        errors.append(f"CHANGELOG.md içinde '## {SECTION}' bölümü yok")
    else:
        start, end = section
        current = [line for line in lines[start:end] if line.strip()]
        if current != [line for line in expected if line.strip()]:
            errors.append(
                f"'{SECTION}' tablosu manifestlerle uyuşmuyor; "
                "`python3 scripts/changelog_check.py --write` ile yenile"
            )
            rows = parse_table_rows(current)
            for module in sorted(manifests):
                if module not in rows:
                    errors.append(f"  tabloda eksik: {module}")
                elif rows[module] != manifests[module]["version"]:
                    errors.append(
                        f"  tabloda bayat: {module} "
                        f"{rows[module]} -> {manifests[module]['version']}"
                    )
            for module in sorted(set(rows) - set(manifests)):
                errors.append(f"  tabloda repoda olmayan modül: {module}")

    latest = latest_versions(text)
    for module, meta in sorted(manifests.items()):
        recorded = latest.get(module)
        if recorded is None:
            errors.append(
                f"{module}: CHANGELOG'da sürüm başlığı yok (manifest {meta['version']})"
            )
        elif recorded != meta["version"]:
            errors.append(
                f"{module}: manifest {meta['version']} != "
                f"CHANGELOG son başlık {recorded}"
            )
    return errors


def write_table(root: Path) -> None:
    changelog = root / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8")
    lines = text.splitlines()
    manifests = load_manifests(root)
    expected = render_table(manifests)
    section = find_section(lines, SECTION)
    if section is None:
        # Giriş bloğundaki "Biçim:" satırından sonra, ilk değişim kaydının üstüne
        anchor = next(
            idx for idx, line in enumerate(lines) if line.startswith("Biçim:")
        )
        insert_at = anchor + 1
        block = [""] + expected
        lines[insert_at:insert_at] = block
    else:
        start, end = section
        trailing = [""] if end < len(lines) else []
        lines[start:end] = expected + trailing
    changelog.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="denetle (varsayılan)")
    parser.add_argument(
        "--write", action="store_true", help="sürüm tablosunu CHANGELOG.md'ye yaz"
    )
    parser.add_argument(
        "--root", type=Path, default=repo_root(), help=argparse.SUPPRESS
    )
    args = parser.parse_args()
    if args.write:
        write_table(args.root)
        print("CHANGELOG.md sürüm tablosu manifestlerden yenilendi.")
        return 0
    errors = check(args.root)
    if errors:
        print("CHANGELOG.md denetimi başarısız:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("CHANGELOG.md denetimi tamam: tablo ve modül sürümleri manifestlerle uyumlu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
