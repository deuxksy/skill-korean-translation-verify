#!/usr/bin/env python3
"""
One-time script to add Korean (ko) language support to GL.iNet docs.
Run from repository root: python scripts/add-korean.py
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from ruamel.yaml import YAML

# Repository root (script is in scripts/)
REPO_ROOT = Path(__file__).parent.parent

DOCS_DIR = REPO_ROOT / "docs"
EN_DIR = DOCS_DIR / "en"
KO_DIR = DOCS_DIR / "ko"

# Languages to update alternate links
LANGUAGES = ["en", "de", "es", "jp"]


def create_directory_structure():
    """Create docs/ko/ directory structure."""
    print("Creating directory structure...")

    # Create main directories
    (KO_DIR / "docs").mkdir(parents=True)
    (KO_DIR / "overrides").mkdir(parents=True)

    print(f"  Created: {KO_DIR}/docs/")
    print(f"  Created: {KO_DIR}/overrides/")


def copy_english_docs():
    """Copy all English docs to Korean directory."""
    print("Copying English documentation files...")

    en_docs = EN_DIR / "docs"
    ko_docs = KO_DIR / "docs"

    # Copy all files preserving structure
    for item in en_docs.iterdir():
        dest = ko_docs / item.name
        if item.is_dir():
            shutil.copytree(item, dest)
            print(f"  Copied directory: {item.name}/")
        else:
            shutil.copy2(item, dest)
            print(f"  Copied file: {item.name}")

    # Copy overrides
    en_overrides = EN_DIR / "overrides"
    ko_overrides = KO_DIR / "overrides"

    if en_overrides.exists():
        # Remove empty overrides dir we created
        ko_overrides.rmdir()
        shutil.copytree(en_overrides, ko_overrides)
        print(f"  Copied: overrides/")


def generate_mkdocs_yml():
    """Generate Korean mkdocs.yml from English version."""
    print("Generating mkdocs.yml...")

    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.allow_duplicate_keys = True

    # Read English mkdocs.yml
    en_yml_path = EN_DIR / "mkdocs.yml"
    with open(en_yml_path, "r", encoding="utf-8") as f:
        config = yaml.load(f)

    # Modify for Korean
    config["site_url"] = config["site_url"].replace("/en/", "/ko/")
    config["theme"]["language"] = "ko"

    # Update alternate languages
    if "extra" in config and "alternate":
        for alt in config["extra"]["alternate"]:
            if alt.get("lang") == "en":
                # Add Korean after existing entries
                korean_entry = {
                    "name": "한국어",
                    "link": "/router/ko/4/",
                    "lang": "ko"
                }
                config["extra"]["alternate"].append(korean_entry)
                break

    # Write Korean mkdocs.yml
    ko_yml_path = KO_DIR / "mkdocs.yml"
    with open(ko_yml_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f)

    print(f"  Created: {ko_yml_path}")
    print(f"  site_url: {config['site_url']}")
    print(f"  theme.language: {config['theme']['language']}")


def create_translation_guide():
    """Create TRANSLATING-ko.md with translation guidelines."""
    print("Creating translation guide...")

    guide_content = """# 한국어 번역 가 가이드

이 문서는 GL.iNet 라우터 문서의 한국어 번역을 위한 가이드라인입니다.

## 번역 규칙

### Frontmatter 처리

마크다운 파일의 frontmatter는 다음 필드를 유지해야 합니다:
- `hash` - 변경하지 않음 (고유 ID)
- `slug` - 변경하지 않음 (URL 경로 유지)
- `publish` - 변경하지 않음

### 커스텀 앵커 보존

제목에 커스텀 앵커가 있는 경우 `{#custom-anchor}` 형식으로 보존해야:

```markdown
<!-- 원문 -->
## Advanced Settings {#advanced-settings}

<!-- 번역 -->
## 고급 설정 {#고급-설정}

<!-- 원문 -->
## Custom Heading Anchors {#custom-heading}

<!-- 번역 -->
## 커스텀 앵커 보존
```

```markdown

### 링크 업데이트

모든 내부 링크에서 `/en/`을 `/ko/`로 변경하세요:

```markdown
<!-- 원문 -->
[Setup Guide](../../../tutorials/first_time_setup)

<!-- 번역 -->
[설정 가이드드](../../../tutorials/first_time_setup)
```

```markdown

### 이미지 경로

`https://static.gl-inet.com/`로 시작하는 이미지 URL은 공통 자산이므로 변경하지 않습니다:

```markdown

## 주요 용어 번역

| English | Korean |
|---------|--------|
| Router | 라우터 |
| Firmware | 펌웨어 |
| VPN | VPN |
| Client | 클라이언트 |
| Server | 서버 |
| Settings | 설정 |
| Interface | 인터페이스 |
| Network | 네트워크 |
| Wireless | 무선 |
| Ethernet | 이더넷 |
| Repeater | 리피터 |
| Tethering | 테더링 |
| Cellular | 셀룰러 |
| Firewall | 방화벽 |
| Port Forwarding | 포트 포워딩 |

## 번역 상태 추적

번역이 완료된 파일의 frontmatter에 다음을을 추가해야:

```yaml
translated: true
translated_date: 2026-03-25
translator: "Your Name"
```
"""

    guide_path = KO_DIR / "TRANSLATING-ko.md"
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(guide_content)

    print(f"  Created: {guide_path}")


def update_alternate_links():
    """Add Korean to alternate links in all language mkdocs.yml files."""
    print("Updating alternate links in existing mkdocs.yml files...")

    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.allow_duplicate_keys = True

    korean_entry = {
        "name": "한국어",
        "link": "/router/ko/4/",
        "lang": "ko"
    }

    for lang in LANGUAGES:
        yml_path = DOCS_DIR / lang / "mkdocs.yml"

        # Create backup
        backup_path = Path(str(yml_path) + ".bak")
        shutil.copy2(yml_path, backup_path)
        print(f"  Backup: {backup_path}")

        # Read, modify, write
        with open(yml_path, "r", encoding="utf-8") as f:
            config = yaml.load(f)

        # Check if Korean already exists
        if "extra" in config and "alternate":
            has_korean = any(
                alt.get("lang") == "ko"
                for alt in config["extra"]["alternate"]
            )
            if not has_korean:
                config["extra"]["alternate"].append(korean_entry)
                print(f"  Added Korean to: {lang}/mkdocs.yml")
            else:
                print(f"  Korean already in: {lang}/mkdocs.yml (skipping)")

        with open(yml_path, "w", encoding="utf-8") as f:
            yaml.dump(config, f)

    print()


def commit_changes():
    """Stage and commit all changes."""
    print("Committing changes...")

    # Stage Korean directory
    subprocess.run(["git", "add", "docs/ko/"], check=True)
    print("  Staged: docs/ko/")

    # Stage modified mkdocs.yml files
    for lang in LANGUAGES:
        yml_path = DOCS_DIR / lang / "mkdocs.yml"
        subprocess.run(["git", "add", str(yml_path)], check=True)
        print(f"  Staged: docs/{lang}/mkdocs.yml")

    # Commit
    result = subprocess.run(
        ["git", "commit", "-m", "feat: add Korean (ko) language support"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(f"\n  Committed: {result.stdout.strip()}")
    else:
        print(f"\n  Commit failed: {result.stderr}")
        print("  Please commit manually.")


def main():
    print("=== Adding Korean Language Support ===\n")

    # Safety check: ensure docs/ko doesn't exist
    if KO_DIR.exists():
        print(f"ERROR: {KO_DIR} already exists. Aborting.")
        sys.exit(1)

    print("Safety check passed: docs/ko/ does not exist")
    print("Ready to proceed.")

    # Step 1: Create directories
    create_directory_structure()
    print()

    # Step 2: Copy English docs
    copy_english_docs()
    print()

    # Step 3: Generate mkdocs.yml
    generate_mkdocs_yml()
    print()

    # Step 4: Create translation guide
    create_translation_guide()
    print()

    # Step 5: Update alternate links
    update_alternate_links()

    # Step 6: Commit changes
    commit_changes()

    print()
    print("=== Korean Language Support Added Successfully ===")
    print()
    print("Next steps:")
    print("1. Preview: mkdocs serve -f docs/ko/mkdocs.yml")
    print("2. Translate: docs/ko/TRANSLATING-ko.md")
    print("3. Push: git push origin master")


if __name__ == "__main__":
    main()
