# Security Policy & Audit Summary

## Security Architecture

This repository implements two self-contained scientific simulation suites (`exp1_closed_system/` and `exp2_open_system/`) and static HTML visualizations (`index.html`, `exp1_closed_system/dashboard.html`, and `exp2_open_system/open_dual_earth_dashboard.html`).

### 1. Zero Third-Party Python Supply-Chain Surface
- All simulation engines, statistical routines, Sobol quasi-Monte Carlo samplers, audit tests, and builders run exclusively on the **Python 3.12+ standard library** (`math`, `random`, `statistics`, `json`, `dataclasses`, `pathlib`, `concurrent.futures`, `subprocess`, `shutil`, `os`, `sys`, `time`, `typing`).
- Zero external PyPI packages are required or installed (`requirements.txt` contains no third-party dependencies).
- No dynamic code execution primitives (`eval`, `exec`, `compile`, `pickle`, `marshal`, or `shell=True`) are used anywhere in the repository.
- Zero outbound network requests are made by the Python simulation or analysis scripts.

### 2. Static HTML Dashboards & Content Security Policy (CSP)
- **Strict CSP Headers:**
  - `index.html` enforces a zero-script policy (`default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'`).
  - Both interactive dashboards enforce a locked-down CSP (`default-src 'none'; script-src 'unsafe-inline' https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js; style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'`) and `<meta name="referrer" content="no-referrer" />`.
- **Safe Inline JSON Serialization:** `build_dashboard.py` validates `dashboard_data.json` via `json.loads()` and escapes `</` (`<\/`), `<!--` (`<\!--`), U+2028, and U+2029 before embedding into `<script>` blocks to prevent script-breakout injection.
- **HTML Entity Escaping:** Dynamic string labels rendered in dashboard tables and tooltips pass through an HTML entity sanitizer (`escHtml`).

### 3. Headless PDF Export Hardening
- `generate_report.py` resolves Chrome/Chromium via `shutil.which` (degrading gracefully if absent), disables extensions, sync, and background networking (`--disable-extensions`, `--disable-background-networking`, `--disable-sync`), enforces a 60-second execution timeout (`timeout=60`), and attempts sandboxed headless rendering first before falling back to `--no-sandbox` in container/VM environments without user-namespace support.

### 4. Secrets & Path Hygiene
- Pre-commit scans verify zero API keys, OAuth tokens, private keys, `.env` files, or absolute machine-specific user/system directory paths across all tracked files.

## Running Security & Invariant Verification

```bash
# Run physics & numerical invariant audits
python3 exp1_closed_system/audit_tests.py
python3 exp2_open_system/audit_tests.py
```

## Reporting a Vulnerability

If you discover a security issue in the simulation code or interactive dashboards, please open a GitHub issue or use GitHub's private vulnerability reporting feature on this repository.
