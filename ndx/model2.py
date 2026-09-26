"""Model 2: LLM fundamental fair-value divergence (live-only, manual capture).

Why live-only: every LLM has seen what the NDX did on any historical date, so a
backfilled series is contaminated. The log therefore starts on the first real
session and cannot be extended backwards.

Workflow (no API keys):
 1. The daily run writes reports/model2_prompt.md for session D.
 2. The user pastes it into Claude, Gemini, Perplexity and Copilot, and pastes
    each JSON reply into the "Model 2 session" GitHub issue form.
 3. The model2-ingest workflow parses the issue into data/model2_log.csv.
 4. The daily report computes divergence = actual NDX return - consensus.

Contamination control: the prompt forbids using price data for session D, but
browsing models can see it anyway. Each entry records whether the model used
web search; the report shows the consensus with and without those entries.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from . import config as C

LLMS = ["claude", "gemini", "perplexity", "copilot"]
LOG = C.DATA_OUT / "model2_log.csv"
REPO = "phykit/ndx-framework"
MIN_SESSIONS = 60

PROMPT = """You are a sell-side equity strategist estimating the FUNDAMENTAL fair-value
change of the Nasdaq-100 index (NDX) for ONE trading session.

Session: {date} (US regular trading hours, from the prior session's 16:00 ET close
to 16:00 ET on {date}).

Task
1. Identify the fundamental information released in that window that is material
   to Nasdaq-100 constituents in aggregate: macroeconomic data releases versus
   consensus, central-bank decisions and communication, earnings and guidance
   from Nasdaq-100 constituents (weight the mega-caps appropriately), policy,
   regulatory, trade or geopolitical developments.
2. For each driver, state its direction and your estimate of its contribution to
   NDX fair value in percentage points.
3. Sum these into a single estimate of the percentage change in NDX fair value.

Strict rules
- Do NOT look up, use or mention the price, return or level on {date} of the
  Nasdaq-100, S&P 500, any equity index, ETF, index future or individual stock,
  and do not use market commentary that reports how stocks moved. The purpose
  is to estimate what the move SHOULD have been from information alone.
- If no material information was released, the answer is close to 0.
- Report honestly whether you used web search.

Reply with ONLY this JSON, no other text:
{{"session_date": "{date}",
  "fair_value_change_pct": <number, e.g. -0.45>,
  "confidence": "<low|medium|high>",
  "used_web_search": <true|false>,
  "drivers": [{{"item": "<short description>", "contribution_pct": <number>}}]}}
"""


def write_prompt(session_date: str) -> str:
    text = PROMPT.format(date=session_date)
    url = (f"https://github.com/{REPO}/issues/new?template=model2.yml"
           f"&title=Model+2+session+{session_date}&session_date={session_date}")
    C.REPORTS.mkdir(parents=True, exist_ok=True)
    (C.REPORTS / "model2_prompt.md").write_text(
        f"# Model 2 prompt for session {session_date}\n\n"
        f"Paste the block below into Claude, Gemini, Perplexity and Copilot, then "
        f"[submit the replies here]({url}).\n\n```text\n{text}```\n")
    return url


# ------------------------------------------------------------ issue parsing
def _sections(body: str) -> dict[str, str]:
    parts = re.split(r"^###\s+", body, flags=re.M)
    out = {}
    for p in parts[1:]:
        head, _, rest = p.partition("\n")
        val = rest.strip()
        out[head.strip().lower()] = "" if val == "_No response_" else val
    return out


def _extract_json(text: str) -> dict | None:
    text = re.sub(r"```(?:json)?", "", text)
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        # tolerate a bare number reply
        return None


def parse_issue(body: str, issue_number: int | None = None) -> list[dict]:
    sec = _sections(body)
    date = next((v for k, v in sec.items() if k.startswith("session date")), "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError(f"Invalid session date: {date!r}")
    browsed_box = next((v for k, v in sec.items() if k.startswith("web search")), "")
    rows = []
    for llm in LLMS:
        raw = next((v for k, v in sec.items() if k.startswith(llm)), "")
        if not raw:
            continue
        js = _extract_json(raw)
        if js is not None and "fair_value_change_pct" in js:
            fv = float(js["fair_value_change_pct"])
            self_browse = bool(js.get("used_web_search", False))
            conf = js.get("confidence")
            n_drivers = len(js.get("drivers", []) or [])
        else:
            m = re.search(r"-?\d+(?:\.\d+)?", raw)
            if not m:
                continue
            fv, self_browse, conf, n_drivers = float(m.group(0)), False, None, 0
        box = re.search(rf"- \[[xX]\]\s*{llm}", browsed_box, flags=re.I) is not None
        rows.append(dict(session_date=date, llm=llm, fv_pct=fv,
                         used_web_search=bool(self_browse or box), confidence=conf,
                         n_drivers=n_drivers, issue=issue_number))
    if not rows:
        raise ValueError("No LLM replies could be parsed")
    return rows


def ingest(body: str, issue_number: int | None = None) -> pd.DataFrame:
    new = pd.DataFrame(parse_issue(body, issue_number))
    old = pd.read_csv(LOG) if LOG.exists() else pd.DataFrame(columns=new.columns)
    key = set(zip(new.session_date, new.llm))
    old = old[[(d, l) not in key for d, l in zip(old.session_date, old.llm)]]  # resubmission replaces
    out = pd.concat([old, new], ignore_index=True).sort_values(["session_date", "llm"])
    LOG.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(LOG, index=False)
    return new


# ------------------------------------------------------------ divergence
def divergence(ndx: pd.Series) -> pd.DataFrame:
    if not LOG.exists():
        return pd.DataFrame()
    lg = pd.read_csv(LOG)
    if lg.empty:
        return pd.DataFrame()
    lg["session_date"] = pd.to_datetime(lg["session_date"])
    ret = 100 * ndx.pct_change()
    g = lg.groupby("session_date")
    out = pd.DataFrame({
        "consensus_all": g["fv_pct"].mean(),
        "consensus_clean": lg[~lg["used_web_search"].astype(bool)].groupby("session_date")["fv_pct"].mean(),
        "dispersion": g["fv_pct"].std(),
        "n_llms": g["fv_pct"].count(),
        "n_browsed": g["used_web_search"].sum(),
    })
    out["actual_pct"] = ret.reindex(out.index)
    out["divergence"] = out["actual_pct"] - out["consensus_all"]
    out["divergence_clean"] = out["actual_pct"] - out["consensus_clean"]
    out["abs_div_5"] = out["divergence"].abs().rolling(5, min_periods=3).mean()
    return out


def status(div: pd.DataFrame) -> str:
    n = 0 if div.empty else int(div["actual_pct"].notna().sum())
    if n < MIN_SESSIONS:
        return f"{n}/{MIN_SESSIONS} sessions logged; no inference until {MIN_SESSIONS}."
    return f"{n} sessions logged; evaluation active."


def evaluate(div: pd.DataFrame, tg: pd.DataFrame) -> dict | None:
    """Only runs once MIN_SESSIONS sessions exist with a known forward target."""
    if div.empty:
        return None
    d = pd.concat([div["divergence"].abs(), tg["fwd_maxdd_21"]], axis=1, sort=True).dropna()
    if len(d) < MIN_SESSIONS:
        return None
    from scipy import stats
    ic = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1]).statistic
    n_eff = len(d) / C.TARGET_HORIZON
    t = ic * np.sqrt(max(n_eff - 2, 1)) / np.sqrt(max(1 - ic ** 2, 1e-9))
    return dict(n=len(d), ic=float(ic), t=float(t))
