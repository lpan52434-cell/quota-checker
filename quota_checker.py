#!/usr/bin/env python3
"""quota_checker.py — 内置免费AI服务重置规则表，打印各服务额度与下次重置倒计时。

规则表（内置）:
  腾讯 TokenHub : 每模型 100万 tokens / 1年
  flm          : 每天 1000万 tokens / 08:00 重置
  Groq         : 每天 20万 tokens
  Plugsky      : 每天 5万 tokens
  Coarena      : pricing=0 免费模型 / 00:00 UTC 重置（北京时间 08:00）
  DreamPrompting: 滚动24小时 50万 tokens + 5000次请求（无固定重置时刻）

仅使用 Python 标准库。用法: python quota_checker.py [-h] [--json]
"""

import json
import sys
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List


@dataclass
class Service:
    name: str
    quota: str
    period: str  # "daily" | "daily_utc" | "yearly" | "rolling"
    reset_hour: int = 0
    reset_minute: int = 0
    note: str = ""


SERVICES: List[Service] = [
    Service(
        name="腾讯 TokenHub",
        quota="每模型 100万 tokens",
        period="yearly",
        note="每模型 100万 tokens，1 年到期（按下一自然年 1 月 1 日 00:00 计）",
    ),
    Service(
        name="flm",
        quota="每天 1000万 tokens",
        period="daily",
        reset_hour=8,
        reset_minute=0,
        note="每天 08:00 重置",
    ),
    Service(
        name="Groq",
        quota="每天 20万 tokens",
        period="daily",
        note="每天 00:00 重置（以本机本地时间计）",
    ),
    Service(
        name="Coarena",
        quota="pricing=0 免费模型",
        period="daily_utc",
        reset_hour=0,
        reset_minute=0,
        note="00:00 UTC 重置（北京时间 08:00）；30 RPM / 2 并发，账号日上限未公布；请求会被存档，只派非敏感",
    ),
    Service(
        name="DreamPrompting",
        quota="滚动24h 50万 tokens",
        period="rolling",
        note="滚动 24 小时窗口：500,000 tokens + 5,000 次请求，无固定重置时刻，用量随时间滑出窗口；100 请求/分钟，单请求输入上限 5,000 tokens；忙时免费账号可能被暂停，只派非敏感",
    ),
    Service(
        name="Plugsky",
        quota="每天 5万 tokens",
        period="daily",
        note="每天 00:00 重置（以本机本地时间计）",
    ),
]


def display_width(text: str) -> int:
    """终端显示宽度（CJK 字符按 2 列计）。"""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def pad(text: str, width: int) -> str:
    """按显示宽度右侧补空格。"""
    return text + " " * max(0, width - display_width(text))


def next_daily_reset(now: datetime, hour: int, minute: int) -> datetime:
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return target


def next_yearly_reset(now: datetime) -> datetime:
    target = datetime(now.year, 1, 1, 0, 0, 0, tzinfo=now.tzinfo)
    if target <= now:
        target = datetime(now.year + 1, 1, 1, 0, 0, 0, tzinfo=now.tzinfo)
    return target


def next_reset(service: Service, now: datetime):
    if service.period == "daily":
        return next_daily_reset(now, service.reset_hour, service.reset_minute)
    if service.period == "daily_utc":
        now_utc = now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
        target_utc = next_daily_reset(now_utc, service.reset_hour, service.reset_minute)
        local = target_utc.astimezone(now.tzinfo) if now.tzinfo else target_utc.astimezone().replace(tzinfo=None)
        return local
    if service.period == "yearly":
        return next_yearly_reset(now)
    if service.period == "rolling":
        return None  # 滚动窗口无固定重置时刻
    raise ValueError(f"未知周期: {service.period}")


def format_countdown(delta: timedelta) -> str:
    total = max(0, int(delta.total_seconds()))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    if days:
        return f"{days}天 {hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def render(now: datetime) -> str:
    col1, col2, col3 = 18, 26, 20
    lines: List[str] = []
    lines.append(f"当前时间: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    lines.append("=" * (col1 + col2 + col3 + 14))
    lines.append(
        pad("服务", col1)
        + pad("额度", col2)
        + pad("下次重置(本地)", col3)
        + "倒计时"
    )
    lines.append("-" * (col1 + col2 + col3 + 14))
    for svc in SERVICES:
        nr = next_reset(svc, now)
        if nr is None:
            lines.append(pad(svc.name, col1) + pad(svc.quota, col2)
                         + pad("滚动窗口", col3) + "—")
        else:
            cd = format_countdown(nr - now)
            lines.append(
                pad(svc.name, col1)
                + pad(svc.quota, col2)
                + pad(nr.strftime("%Y-%m-%d %H:%M"), col3)
                + cd
            )
    lines.append("-" * (col1 + col2 + col3 + 14))
    lines.append("备注:")
    for svc in SERVICES:
        if svc.note:
            lines.append(f"  - {svc.name}: {svc.note}")
    return "\n".join(lines)


def render_json(now: datetime) -> str:
    rows = []
    for svc in SERVICES:
        nr = next_reset(svc, now)
        rows.append({
            "service": svc.name,
            "quota": svc.quota,
            "next_reset_local": nr.strftime("%Y-%m-%d %H:%M") if nr else None,
            "countdown_seconds": max(0, int((nr - now).total_seconds())) if nr else None,
            "note": svc.note,
        })
    return json.dumps({"now": now.strftime("%Y-%m-%d %H:%M:%S"), "services": rows},
                      ensure_ascii=False, indent=2)


def main(argv: List[str]) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    now = datetime.now()
    print(render_json(now) if "--json" in argv else render(now))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
