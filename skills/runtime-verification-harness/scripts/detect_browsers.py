#!/usr/bin/env python3
"""Detect installed local browsers and existing automation drivers as structured JSON."""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path
from typing import Any

ENV_OVERRIDES = (
    "VERIFY_BROWSER_PATH",
    "BROWSER_PATH",
    "BRAVE_PATH",
    "CHROME_PATH",
    "CHROMIUM_PATH",
    "EDGE_PATH",
    "FIREFOX_PATH",
    "PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH",
    "PUPPETEER_EXECUTABLE_PATH",
)

BROWSER_SPECS: tuple[dict[str, Any], ...] = (
    {
        "id": "brave",
        "name": "Brave",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": [
            "brave-browser",
            "brave",
            "brave-browser-stable",
            "brave-browser-beta",
            "brave-browser-nightly",
        ],
        "linux_paths": [
            "/usr/bin/brave-browser",
            "/usr/bin/brave",
            "/opt/brave.com/brave/brave-browser",
            "/snap/bin/brave",
        ],
        "flatpak_ids": ["com.brave.Browser"],
        "macos_paths": [
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "~/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ],
        "windows_paths": [
            "BraveSoftware/Brave-Browser/Application/brave.exe",
            "BraveSoftware/Brave-Browser-Beta/Application/brave.exe",
            "BraveSoftware/Brave-Browser-Nightly/Application/brave.exe",
        ],
        "hints": ("brave",),
    },
    {
        "id": "chromium",
        "name": "Chromium",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": ["chromium", "chromium-browser", "ungoogled-chromium"],
        "linux_paths": [
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
            "/snap/bin/chromium",
        ],
        "flatpak_ids": [
            "org.chromium.Chromium",
            "io.github.ungoogled_software.ungoogled_chromium",
        ],
        "macos_paths": [
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "~/Applications/Chromium.app/Contents/MacOS/Chromium",
        ],
        "windows_paths": ["Chromium/Application/chrome.exe"],
        "hints": ("chromium", "ungoogled-chromium"),
    },
    {
        "id": "chrome",
        "name": "Google Chrome",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": [
            "google-chrome",
            "google-chrome-stable",
            "google-chrome-beta",
            "google-chrome-unstable",
            "chrome",
        ],
        "linux_paths": [
            "/usr/bin/google-chrome",
            "/usr/bin/google-chrome-stable",
            "/opt/google/chrome/chrome",
        ],
        "flatpak_ids": ["com.google.Chrome"],
        "macos_paths": [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        ],
        "windows_paths": [
            "Google/Chrome/Application/chrome.exe",
            "Google/Chrome Beta/Application/chrome.exe",
            "Google/Chrome SxS/Application/chrome.exe",
        ],
        "hints": ("google-chrome",),
    },
    {
        "id": "edge",
        "name": "Microsoft Edge",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": [
            "microsoft-edge",
            "microsoft-edge-stable",
            "microsoft-edge-beta",
            "microsoft-edge-dev",
            "msedge",
        ],
        "linux_paths": [
            "/usr/bin/microsoft-edge",
            "/usr/bin/microsoft-edge-stable",
            "/opt/microsoft/msedge/msedge",
        ],
        "flatpak_ids": ["com.microsoft.Edge"],
        "macos_paths": [
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "~/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ],
        "windows_paths": ["Microsoft/Edge/Application/msedge.exe"],
        "hints": ("microsoft-edge", "msedge"),
    },
    {
        "id": "vivaldi",
        "name": "Vivaldi",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": ["vivaldi", "vivaldi-stable", "vivaldi-snapshot"],
        "linux_paths": [
            "/usr/bin/vivaldi",
            "/usr/bin/vivaldi-stable",
            "/opt/vivaldi/vivaldi",
        ],
        "flatpak_ids": ["com.vivaldi.Vivaldi"],
        "macos_paths": [
            "/Applications/Vivaldi.app/Contents/MacOS/Vivaldi",
            "~/Applications/Vivaldi.app/Contents/MacOS/Vivaldi",
        ],
        "windows_paths": ["Vivaldi/Application/vivaldi.exe"],
        "hints": ("vivaldi",),
    },
    {
        "id": "opera",
        "name": "Opera",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": ["opera", "opera-stable", "opera-beta"],
        "linux_paths": ["/usr/bin/opera", "/snap/bin/opera"],
        "flatpak_ids": ["com.opera.Opera"],
        "macos_paths": [
            "/Applications/Opera.app/Contents/MacOS/Opera",
            "~/Applications/Opera.app/Contents/MacOS/Opera",
        ],
        "windows_paths": ["Opera/opera.exe", "Programs/Opera/opera.exe"],
        "hints": ("opera",),
    },
    {
        "id": "thorium",
        "name": "Thorium",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": ["thorium-browser", "thorium"],
        "linux_paths": [
            "/usr/bin/thorium-browser",
            "/opt/chromium.org/thorium/thorium-browser",
        ],
        "flatpak_ids": [],
        "macos_paths": ["/Applications/Thorium.app/Contents/MacOS/Thorium"],
        "windows_paths": ["Thorium/Application/thorium.exe"],
        "hints": ("thorium",),
    },
    {
        "id": "arc",
        "name": "Arc",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
        "bins": [],
        "linux_paths": [],
        "flatpak_ids": [],
        "macos_paths": [
            "/Applications/Arc.app/Contents/MacOS/Arc",
            "~/Applications/Arc.app/Contents/MacOS/Arc",
        ],
        "windows_paths": [],
        "hints": ("arc",),
    },
    {
        "id": "firefox",
        "name": "Firefox",
        "family": "gecko",
        "protocols": ["bidi", "webdriver", "marionette"],
        "bins": [
            "firefox",
            "firefox-esr",
            "firefox-developer-edition",
            "firefox-nightly",
        ],
        "linux_paths": ["/usr/bin/firefox", "/snap/bin/firefox"],
        "flatpak_ids": ["org.mozilla.firefox"],
        "macos_paths": [
            "/Applications/Firefox.app/Contents/MacOS/firefox",
            "/Applications/Firefox Developer Edition.app/Contents/MacOS/firefox",
            "~/Applications/Firefox.app/Contents/MacOS/firefox",
        ],
        "windows_paths": [
            "Mozilla Firefox/firefox.exe",
            "Firefox Developer Edition/firefox.exe",
        ],
        "hints": ("firefox",),
    },
    {
        "id": "librewolf",
        "name": "LibreWolf",
        "family": "gecko",
        "protocols": ["bidi", "webdriver", "marionette"],
        "bins": ["librewolf"],
        "linux_paths": ["/usr/bin/librewolf"],
        "flatpak_ids": ["io.gitlab.librewolf-community"],
        "macos_paths": [
            "/Applications/LibreWolf.app/Contents/MacOS/librewolf",
            "~/Applications/LibreWolf.app/Contents/MacOS/librewolf",
        ],
        "windows_paths": ["LibreWolf/librewolf.exe"],
        "hints": ("librewolf",),
    },
    {
        "id": "zen",
        "name": "Zen Browser",
        "family": "gecko",
        "protocols": ["bidi", "webdriver", "marionette"],
        "bins": ["zen-browser", "zen"],
        "linux_paths": [
            "/usr/bin/zen-browser",
            "/opt/zen-browser-bin/zen-bin",
            "~/.local/bin/zen-browser",
        ],
        "flatpak_ids": ["app.zen_browser.zen", "io.github.zen_browser.zen"],
        "macos_paths": [
            "/Applications/Zen Browser.app/Contents/MacOS/zen",
            "/Applications/Zen.app/Contents/MacOS/zen",
            "~/Applications/Zen Browser.app/Contents/MacOS/zen",
        ],
        "windows_paths": ["Zen Browser/zen.exe"],
        "hints": ("zen-browser", "zen_browser", "zen.desktop"),
    },
    {
        "id": "waterfox",
        "name": "Waterfox",
        "family": "gecko",
        "protocols": ["bidi", "webdriver", "marionette"],
        "bins": ["waterfox"],
        "linux_paths": ["/usr/bin/waterfox", "/opt/waterfox/waterfox"],
        "flatpak_ids": ["net.waterfox.waterfox"],
        "macos_paths": [
            "/Applications/Waterfox.app/Contents/MacOS/waterfox",
            "~/Applications/Waterfox.app/Contents/MacOS/waterfox",
        ],
        "windows_paths": ["Waterfox/waterfox.exe"],
        "hints": ("waterfox",),
    },
    {
        "id": "floorp",
        "name": "Floorp",
        "family": "gecko",
        "protocols": ["bidi", "webdriver", "marionette"],
        "bins": ["floorp"],
        "linux_paths": ["/usr/bin/floorp"],
        "flatpak_ids": ["one.ablaze.floorp"],
        "macos_paths": [
            "/Applications/Floorp.app/Contents/MacOS/floorp",
            "~/Applications/Floorp.app/Contents/MacOS/floorp",
        ],
        "windows_paths": ["Ablaze Floorp/floorp.exe"],
        "hints": ("floorp",),
    },
    {
        "id": "safari",
        "name": "Safari",
        "family": "webkit",
        "protocols": ["webdriver"],
        "bins": [],
        "linux_paths": [],
        "flatpak_ids": [],
        "macos_paths": ["/Applications/Safari.app/Contents/MacOS/Safari"],
        "windows_paths": [],
        "hints": ("safari",),
    },
    {
        "id": "epiphany",
        "name": "GNOME Web (Epiphany)",
        "family": "webkit",
        "protocols": ["webdriver"],
        "bins": ["epiphany"],
        "linux_paths": ["/usr/bin/epiphany"],
        "flatpak_ids": ["org.gnome.Epiphany"],
        "macos_paths": [],
        "windows_paths": [],
        "hints": ("epiphany",),
    },
)

NODE_AUTOMATION_PKGS = (
    "playwright",
    "playwright-core",
    "@playwright/test",
    "puppeteer",
    "puppeteer-core",
    "chrome-remote-interface",
    "selenium-webdriver",
    "webdriverio",
    "cypress",
    "vitest",
)

PYTHON_AUTOMATION_PKGS = (
    "playwright",
    "selenium",
    "websockets",
    "httpx",
    "pytest",
)

SYSTEM_DRIVER_BINS = (
    "chromedriver",
    "geckodriver",
    "msedgedriver",
    "safaridriver",
    "WebKitWebDriver",
)


def _is_executable_file(path: Path) -> bool:
    return path.is_file() and os.access(path, os.X_OK)


def _infer_spec_from_text(text: str) -> dict[str, Any]:
    lowered = text.lower()
    for spec in BROWSER_SPECS:
        if spec["id"] in lowered or any(hint in lowered for hint in spec["hints"]):
            return spec
    if "chrome" in lowered:
        for spec in BROWSER_SPECS:
            if spec["id"] == "chrome":
                return spec
    return {
        "id": "custom",
        "name": "Custom Browser",
        "family": "chromium",
        "protocols": ["cdp", "webdriver", "bidi"],
    }


def _detect_system_default_id() -> str | None:
    browser_env = os.environ.get("BROWSER", "").strip()
    if browser_env:
        first = browser_env.split(os.pathsep)[0].strip()
        if first:
            inferred = _infer_spec_from_text(first)
            if inferred["id"] != "custom":
                return inferred["id"]

    if platform.system().lower() == "linux":
        mime_files = (
            Path("~/.config/mimeapps.list").expanduser(),
            Path("~/.local/share/applications/mimeapps.list").expanduser(),
            Path("/etc/xdg/mimeapps.list"),
        )
        for mime_file in mime_files:
            if not mime_file.is_file():
                continue
            try:
                content = mime_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            in_default_section = False
            for raw_line in content.splitlines():
                line = raw_line.strip()
                if line.startswith("[") and line.endswith("]"):
                    in_default_section = line == "[Default Applications]"
                    continue
                if not in_default_section:
                    continue
                if line.startswith(("x-scheme-handler/https=", "x-scheme-handler/http=")):
                    handler = line.split("=", 1)[1].split(";")[0].strip()
                    if handler:
                        inferred = _infer_spec_from_text(handler)
                        if inferred["id"] != "custom":
                            return inferred["id"]
    return None


def _resolve_candidate(raw: str) -> Path | None:
    expanded = Path(raw).expanduser()
    if _is_executable_file(expanded):
        return expanded
    found = shutil.which(raw)
    if found:
        return Path(found)
    return None


def _windows_roots() -> list[Path]:
    roots: list[Path] = []
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        val = os.environ.get(var)
        if val:
            roots.append(Path(val))
    return roots


def _detect_flatpak(app_id: str) -> tuple[str, str] | None:
    export_candidates = (
        Path("/var/lib/flatpak/exports/bin") / app_id,
        Path("~/.local/share/flatpak/exports/bin").expanduser() / app_id,
    )
    for wrapper in export_candidates:
        if _is_executable_file(wrapper):
            return str(wrapper), "executable"

    app_dirs = (
        Path("/var/lib/flatpak/app") / app_id,
        Path("~/.local/share/flatpak/app").expanduser() / app_id,
    )
    if shutil.which("flatpak") and any(d.is_dir() for d in app_dirs):
        return f"flatpak run {app_id}", "flatpak"
    return None


def detect_browsers() -> tuple[list[dict[str, Any]], str | None]:
    system = platform.system().lower()
    default_id = _detect_system_default_id()
    results: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()

    def add_browser(
        spec: dict[str, Any],
        executable: str,
        source: str,
        launch_mode: str = "executable",
        env_var: str | None = None,
    ) -> None:
        canonical = executable
        if launch_mode == "executable":
            try:
                canonical = str(Path(executable).resolve())
            except OSError:
                canonical = executable
        dedupe_key = (spec["id"], canonical)
        if dedupe_key in seen_keys:
            return
        seen_keys.add(dedupe_key)
        entry: dict[str, Any] = {
            "id": spec["id"],
            "name": spec["name"],
            "family": spec["family"],
            "executable": executable,
            "launch_mode": launch_mode,
            "protocols": list(spec["protocols"]),
            "source": source,
            "is_system_default": spec["id"] == default_id,
        }
        if env_var:
            entry["env_var"] = env_var
        results.append(entry)

    for var in ENV_OVERRIDES:
        raw = os.environ.get(var, "").strip()
        if not raw:
            continue
        resolved = _resolve_candidate(raw)
        if resolved is not None:
            spec = _infer_spec_from_text(f"{var} {resolved}")
            add_browser(spec, str(resolved), source="env", env_var=var)

    win_roots = _windows_roots() if system == "windows" else []

    for spec in BROWSER_SPECS:
        for bin_name in spec["bins"]:
            found = shutil.which(bin_name)
            if found:
                add_browser(spec, found, source="path")

        if system == "linux":
            for raw_path in spec["linux_paths"]:
                path = Path(raw_path).expanduser()
                if _is_executable_file(path):
                    add_browser(spec, str(path), source="standard_path")
            for app_id in spec["flatpak_ids"]:
                flatpak_hit = _detect_flatpak(app_id)
                if flatpak_hit is not None:
                    cmd, mode = flatpak_hit
                    add_browser(spec, cmd, source="flatpak", launch_mode=mode)
        elif system == "darwin":
            for raw_path in spec["macos_paths"]:
                path = Path(raw_path).expanduser()
                if _is_executable_file(path):
                    add_browser(spec, str(path), source="standard_path")
        elif system == "windows":
            for root in win_roots:
                for rel in spec["windows_paths"]:
                    path = root / rel
                    if path.is_file():
                        add_browser(spec, str(path), source="standard_path")

    return results, default_id


def detect_project_drivers(root: Path) -> dict[str, Any]:
    node_packages: list[str] = []
    pkg_json = root / "package.json"
    if pkg_json.is_file():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        if isinstance(data, dict):
            all_deps: set[str] = set()
            for key in ("dependencies", "devDependencies", "optionalDependencies"):
                section = data.get(key)
                if isinstance(section, dict):
                    all_deps.update(section.keys())
            node_packages = [pkg for pkg in NODE_AUTOMATION_PKGS if pkg in all_deps]

    python_packages: list[str] = []
    py_texts: list[str] = []
    for fname in ("pyproject.toml", "requirements.txt", "requirements-dev.txt"):
        fpath = root / fname
        if fpath.is_file():
            try:
                py_texts.append(fpath.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                pass
    if py_texts:
        combined = "\n".join(py_texts)
        for pkg in PYTHON_AUTOMATION_PKGS:
            if re.search(rf"(?<![a-zA-Z0-9_-]){re.escape(pkg)}(?![a-zA-Z0-9_-])", combined, re.IGNORECASE):
                python_packages.append(pkg)

    system_webdrivers = [
        {"name": name, "path": path}
        for name in SYSTEM_DRIVER_BINS
        if (path := shutil.which(name))
    ]

    return {
        "node_packages": node_packages,
        "python_packages": python_packages,
        "system_webdrivers": system_webdrivers,
    }


def pick_recommended(
    browsers: list[dict[str, Any]],
    prefer: str | None,
) -> dict[str, Any] | None:
    if not browsers:
        return None

    if prefer:
        target = prefer.strip().lower()
        for entry in browsers:
            if entry["id"] == target:
                return entry

    for entry in browsers:
        if entry["source"] == "env":
            return entry

    for entry in browsers:
        if entry.get("is_system_default"):
            return entry

    for entry in browsers:
        if "cdp" in entry["protocols"]:
            return entry

    return browsers[0]


def build_reuse_hints(
    recommended: dict[str, Any] | None,
    drivers: dict[str, Any],
) -> list[str]:
    if recommended is None:
        return [
            "No local browser matched. Set VERIFY_BROWSER_PATH to an installed browser binary, "
            "or use a direct HTTP/CLI verification runner for non-browser apps."
        ]

    exe = recommended["executable"]
    family = recommended["family"]
    hints: list[str] = []

    if family == "chromium":
        hints.append(
            f"Direct CDP (no Playwright download): launch `{exe} --headless=new "
            "--remote-debugging-port=0 --user-data-dir=<temp-dir>`."
        )
        if recommended["launch_mode"] == "executable":
            hints.append(
                f"Reuse with existing Playwright/Puppeteer without downloading Chromium: "
                f"pass `executablePath: \"{exe}\"` and set `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` "
                "or `PUPPETEER_SKIP_DOWNLOAD=1`."
            )
    elif family == "gecko":
        hints.append(
            f"Gecko/Firefox-family browser detected (`{exe}`): drive via WebDriver BiDi / "
            "`geckodriver`, Selenium, or Playwright Firefox with `executablePath`."
        )
    elif family == "webkit":
        hints.append(
            f"WebKit browser detected (`{exe}`): drive via `safaridriver` (macOS) or "
            "`WebKitWebDriver` (Linux)."
        )

    existing_libs = drivers["node_packages"] + drivers["python_packages"]
    if existing_libs:
        hints.append(
            f"Reuse already-installed project driver(s): {', '.join(existing_libs)}."
        )
    return hints


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Detect installed local browsers (Brave, Chromium, Chrome, Edge, Vivaldi, Opera, "
            "Firefox, LibreWolf, Zen, Safari, etc.) and existing project automation drivers."
        )
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Project root to inspect for existing automation dependencies (default: current directory).",
    )
    parser.add_argument(
        "--prefer",
        default=None,
        help="Preferred browser ID (e.g., brave, firefox, chromium, chrome, edge, vivaldi, zen, safari).",
    )
    parser.add_argument(
        "--protocol",
        choices=("any", "cdp", "bidi", "webdriver"),
        default="any",
        help="Filter detected browsers by supported automation protocol (default: any).",
    )
    parser.add_argument(
        "--fail-if-none",
        action="store_true",
        help="Exit with code 1 if no matching browser is found.",
    )
    args = parser.parse_args()

    all_browsers, default_id = detect_browsers()
    if args.protocol == "any":
        browsers = all_browsers
    else:
        browsers = [b for b in all_browsers if args.protocol in b["protocols"]]

    root_path = Path(args.root).resolve()
    drivers = detect_project_drivers(root_path)
    recommended = pick_recommended(browsers, args.prefer)

    result = {
        "status": "ok" if browsers else "none_found",
        "platform": platform.system().lower(),
        "protocol_filter": args.protocol,
        "system_default_browser": default_id,
        "browser_count": len(browsers),
        "recommended": recommended,
        "browsers": browsers,
        "detected_drivers": drivers,
        "reuse_hints": build_reuse_hints(recommended, drivers),
    }
    print(json.dumps(result, indent=2))
    if args.fail_if_none and not browsers:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
