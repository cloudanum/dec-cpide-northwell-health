#!/usr/bin/env python3
"""Lock-serialized, retry-hardened Kimi WebBridge client for parallel subagents.

Ensures multiple agents can share the Chrome WebBridge daemon safely without
502 Bad Gateway collisions or current-tab race conditions, and captures crisp
widescreen 1864x844 @ 2x Retina screenshots (3728x1688 px) that fill the
1920x980 demo video stage edge-to-edge.
"""
import fcntl
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

SESSION = "cpide-northwell-nextlevel"
DAEMON_URL = "http://127.0.0.1:10086/command"
LOCK_PATH = "/tmp/wb_cpide_northwell.lock"

STAGE_W = 1864
STAGE_H = 844
STAGE_DPR = 2


def _raw_post(action: str, args: dict, timeout: int = 35) -> dict:
    payload = json.dumps({"action": action, "args": args, "session": SESSION}).encode("utf-8")
    last_err = None
    for attempt in range(7):
        try:
            req = urllib.request.Request(
                DAEMON_URL,
                data=payload,
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if not data.get("ok") and "502" in str(data):
                    raise RuntimeError(str(data))
                return data
        except Exception as exc:
            last_err = exc
            time.sleep(0.35 * (attempt + 1))
    raise RuntimeError(f"WebBridge call {action} failed after retries: {last_err}")


class LockedWB:
    def __enter__(self):
        self._fp = open(LOCK_PATH, "w")
        fcntl.flock(self._fp.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            fcntl.flock(self._fp.fileno(), fcntl.LOCK_UN)
        finally:
            self._fp.close()


def tab_call(tab_id: int, action: str, args: dict | None = None, timeout: int = 35) -> dict:
    """Atomically attach to tab_id and run action under a global file lock."""
    args = dict(args or {})
    with LockedWB():
        att = _raw_post("attach_tab", {"tabId": int(tab_id)}, timeout=20)
        if not att.get("ok"):
            raise RuntimeError(f"Failed to attach tab {tab_id}: {att}")
        return _raw_post(action, args, timeout=timeout)


def list_all_tabs() -> list[dict]:
    with LockedWB():
        res = _raw_post("list_browser_tabs", {}, timeout=20)
        return res.get("data", {}).get("tabs", [])


def set_widescreen_viewport(tab_id: int, width: int = STAGE_W, height: int = STAGE_H, dpr: int = STAGE_DPR) -> None:
    tab_call(
        tab_id,
        "cdp",
        {
            "method": "Emulation.setDeviceMetricsOverride",
            "params": {
                "width": width,
                "height": height,
                "deviceScaleFactor": dpr,
                "mobile": False,
            },
        },
    )


def dismiss_console_overlays(tab_id: int) -> None:
    """Safely dismiss non-essential GCP Console banners/tours/cookie bars without touching work."""
    js = """(() => {
      const labels = [
        'Close Gemini chat panel',
        'Close Gemini Cloud Assist',
        'Dismiss',
        'Got it'
      ];
      for (const btn of document.querySelectorAll('button, [role="button"]')) {
        const al = (btn.getAttribute('aria-label') || '').trim();
        const tx = (btn.innerText || '').trim();
        if (labels.some(l => al.includes(l)) || tx === 'Agree' && btn.className.includes('cookie')) {
          try { btn.click(); } catch (e) {}
        }
      }
      return true;
    })()"""
    try:
        tab_call(tab_id, "evaluate", {"code": js})
    except Exception:
        pass


def capture_widescreen(tab_id: int, out_path: str | Path, selector: str | None = None, settle_sec: float = 0.6) -> Path:
    """Set 1864x844 @ 2x Retina widescreen viewport and save PNG to out_path."""
    out = Path(out_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with LockedWB():
        _raw_post("attach_tab", {"tabId": int(tab_id)}, timeout=20)
        if not selector:
            _raw_post(
                "cdp",
                {
                    "method": "Emulation.setDeviceMetricsOverride",
                    "params": {
                        "width": STAGE_W,
                        "height": STAGE_H,
                        "deviceScaleFactor": STAGE_DPR,
                        "mobile": False,
                    },
                },
                timeout=20,
            )
            time.sleep(settle_sec)
        s_args = {"format": "png", "path": str(out)}
        if selector:
            s_args["selector"] = selector
        res = _raw_post("screenshot", s_args, timeout=35)
        if not res.get("ok"):
            raise RuntimeError(f"Screenshot failed on tab {tab_id}: {res}")
    return out


if __name__ == "__main__":
    tabs = list_all_tabs()
    print(f"wb_safe ready — {len(tabs)} browser tabs visible.")
