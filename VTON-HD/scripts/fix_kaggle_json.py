#!/usr/bin/env python3
"""
Normalize and validate %USERPROFILE%/.kaggle/kaggle.json
- read with utf-8-sig to tolerate BOM
- ensure fields `username` and `key` exist and are non-empty
- re-write as utf-8 (no BOM)
- print only masked username and last-4 of key
"""
import json
from pathlib import Path
from datetime import datetime


def mask_username(u: str) -> str:
    if not u:
        return ""
    if len(u) <= 5:
        return u[0] + '***' + u[-1]
    return u[:3] + '***' + u[-2:]


def mask_key(k: str) -> str:
    if not k:
        return ""
    return '***' + k[-4:]


def main():
    kaggle_file = Path.home() / '.kaggle' / 'kaggle.json'
    print(f"Checking: {kaggle_file}")

    if not kaggle_file.exists():
        print("❌ FAILED: File does not exist")
        raise SystemExit(1)

    try:
        # tolerate BOMs
        with open(kaggle_file, 'r', encoding='utf-8-sig') as f:
            cfg = json.load(f)
    except Exception as e:
        print(f"❌ FAILED: Cannot parse JSON - {e}")
        raise SystemExit(1)

    username = cfg.get('username')
    key = cfg.get('key')

    missing = [k for k in ('username', 'key') if not cfg.get(k)]
    if missing:
        print(f"❌ FAILED: Missing fields: {', '.join(missing)}")
        raise SystemExit(1)

    # rewrite normalized JSON with utf-8 (no BOM)
    bak = kaggle_file.with_name('kaggle_bad.json.' + datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'))
    try:
        if not bak.exists():
            # create a backup copy
            kaggle_file.replace(bak)
            # rewrite final file without BOM
            with open(kaggle_file, 'w', encoding='utf-8') as f:
                json.dump({'username': username, 'key': key}, f)
    except Exception:
        # best-effort rewrite without destructive moves
        with open(kaggle_file, 'w', encoding='utf-8') as f:
            json.dump({'username': username, 'key': key}, f)

    # Print masked info only
    print("✓ OK: Credentials file is valid")
    print(f"   - username: {mask_username(username)}")
    print(f"   - key: {mask_key(key)}")


if __name__ == '__main__':
    main()
