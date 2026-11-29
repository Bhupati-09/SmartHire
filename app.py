"""
SmartHire - Streamlit front end (v2).

Design goals
  * Looks like a modern dashboard: dark gradient, rounded cards, semicircle gauges, pills.
  * Never crashes: backend lookup, backend call, result parsing and every section are guarded.
  * Talks to the backend only through predict(resume, job_description).

Run:  streamlit run app.py
"""
from __future__ import annotations

import base64
import dataclasses
import html
import importlib
import inspect
import io
import json
import os
import re
import sys
import time
import traceback
import zipfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import streamlit as st

st.set_page_config(
    page_title="SmartHire | Resume and job fit",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Make imports and relative paths (models/, skills/) work wherever `streamlit run` is launched from.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
try:
    os.chdir(ROOT)
except OSError:
    pass

# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root{
  --text:#F4F6FF; --muted:#9AA3C7; --line:rgba(255,255,255,.09);
  --purple:#8B5CF6; --purple2:#A78BFA; --blue:#3B82F6;
  --good:#34D399; --info:#60A5FA; --warn:#FBBF24; --bad:#F87171;
}
html, body, .stApp, [class*="css"] { font-family:'Inter',-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; }
.stApp {
  color:var(--text);
  background:
    radial-gradient(1100px 620px at 85% 112%, rgba(37,64,214,.60), transparent 62%),
    radial-gradient(900px 520px at -5% -8%, rgba(139,92,246,.22), transparent 58%),
    #070816;
  background-attachment:fixed;
}
#MainMenu, footer { visibility:hidden; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.6rem; padding-bottom:4rem; max-width:1180px; }
section[data-testid="stSidebar"] { background:#080A1C; border-right:1px solid var(--line); }
section[data-testid="stSidebar"] .block-container { padding-top:1.4rem; }

/* ---- sidebar brand ---- */
.brand { display:flex; align-items:center; gap:12px; margin-bottom:6px; }
.brand .logo { width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center;
               background:linear-gradient(135deg,#6D5BFF,#8B5CF6 55%,#3B82F6); font-size:20px; }
.brand .name { font-size:1.25rem; font-weight:800; letter-spacing:-.01em; }
.side-h { font-size:.95rem; font-weight:700; margin:14px 0 8px; color:var(--text); }
.legend-row { display:flex; gap:10px; align-items:flex-start; margin:0 0 9px; font-size:.86rem; color:var(--muted); line-height:1.45; }
.legend-row b { color:var(--text); font-weight:700; }
.dot { display:inline-block; width:10px; height:10px; border-radius:50%; margin-top:5px; flex:none; }
.dot.good{background:var(--good)} .dot.info{background:var(--info)} .dot.warn{background:var(--warn)} .dot.bad{background:var(--bad)}

/* ---- hero ---- */
.hero { text-align:center; padding:18px 10px 8px; }
.hero .logo-c { width:84px; height:84px; border-radius:50%; margin:0 auto 18px; display:flex; align-items:center;
                justify-content:center; font-size:38px;
                background:linear-gradient(135deg,#6D5BFF,#8B5CF6 60%,#6C8CFF);
                box-shadow:0 12px 40px rgba(139,92,246,.45); }
.hero h1 { font-size:2.8rem; font-weight:800; letter-spacing:-.03em; margin:0; color:var(--text); }
.hero p { color:var(--muted); font-size:1.05rem; line-height:1.65; max-width:680px; margin:.7rem auto 0; }

/* ---- section titles ---- */
.sec { font-size:1.45rem; font-weight:700; letter-spacing:-.01em; margin:34px 0 14px; color:var(--text); }
.lbl { font-size:1.05rem; font-weight:700; margin:0 0 8px; color:var(--text); }
.hint { color:var(--muted); font-size:.86rem; margin:6px 0 0; }

/* ---- cards ---- */
.card { background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.03));
        border:1px solid var(--line); border-radius:22px; padding:22px 24px; height:100%; }
.card h4 { margin:0 0 16px; font-size:1.05rem; font-weight:700; color:var(--text); }
.empty { color:var(--muted); font-size:.92rem; padding:12px 14px; border:1px dashed rgba(255,255,255,.16); border-radius:14px; }
.note { color:var(--muted); font-size:.84rem; line-height:1.55; margin-top:12px; }

/* ---- KPI cards ---- */
.kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:16px; }
.kpi { background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.03)); border:1px solid var(--line);
       border-radius:22px; padding:18px 20px; }
.kpi .ic { width:38px; height:38px; border-radius:50%; display:flex; align-items:center; justify-content:center;
           background:rgba(139,92,246,.2); font-size:17px; margin-bottom:12px; }
.kpi .k { color:var(--muted); font-size:.86rem; font-weight:500; }
.kpi .v { font-size:1.55rem; font-weight:800; letter-spacing:-.02em; margin:3px 0 8px; line-height:1.15; }
.kpi .sub { color:var(--muted); font-size:.8rem; margin-top:8px; line-height:1.4; }

/* ---- badges + pills ---- */
.badge { display:inline-block; padding:3px 11px; border-radius:999px; font-size:.78rem; font-weight:700; }
.badge.good{background:rgba(52,211,153,.16);color:var(--good)} .badge.info{background:rgba(96,165,250,.16);color:var(--info)}
.badge.warn{background:rgba(251,191,36,.16);color:var(--warn)} .badge.bad{background:rgba(248,113,113,.16);color:var(--bad)}
.badge.neutral{background:rgba(255,255,255,.08);color:var(--muted)}
.pill { display:inline-block; padding:11px 22px; margin:0 10px 12px 0; border-radius:999px; font-size:.98rem; font-weight:500;
        background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.08); color:var(--text); }
.pill.good{background:rgba(52,211,153,.13);border-color:rgba(52,211,153,.35)}
.pill.info{background:rgba(96,165,250,.13);border-color:rgba(96,165,250,.35)}
.pill.warn{background:rgba(251,191,36,.12);border-color:rgba(251,191,36,.35)}
.pill.bad{background:rgba(248,113,113,.12);border-color:rgba(248,113,113,.35)}
.pill.neutral{opacity:.9}

/* ---- gauges ---- */
.gauges { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; text-align:center; }
.gauge-img { width:100%; max-width:230px; height:auto; }
.g-label { font-size:1.15rem; font-weight:600; margin-top:2px; }
.g-sub { color:var(--muted); font-size:.82rem; margin-top:3px; }

/* ---- segmented bar ---- */
.segs { display:flex; gap:6px; margin:6px 0 18px; }
.seg { height:18px; border-radius:999px; min-width:18px; }
.seg.good{background:var(--good)} .seg.info{background:var(--info)} .seg.warn{background:var(--warn)} .seg.bad{background:var(--bad)}
.lg { display:flex; align-items:center; gap:10px; margin-bottom:10px; font-size:.93rem; color:var(--muted); }
.lg b { margin-left:auto; color:var(--text); font-variant-numeric:tabular-nums; }
.lg .dot { margin-top:0; }

/* ---- donut ---- */
.donut-wrap { display:flex; align-items:center; gap:28px; flex-wrap:wrap; }
.donut { width:170px; height:170px; border-radius:50%; position:relative; flex:none; }
.donut:after { content:""; position:absolute; inset:28px; border-radius:50%; background:#0E1232; }
.donut .c { position:absolute; inset:0; z-index:2; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.donut .c b { font-size:1.5rem; font-weight:800; }
.donut .c span { font-size:.74rem; color:var(--muted); }
.donut-legend { flex:1; min-width:180px; }

/* ---- alert ---- */
.alert { display:flex; gap:12px; padding:15px 20px; border-radius:16px; margin:18px 0 0; font-size:.93rem; line-height:1.55;
         background:rgba(251,191,36,.10); border:1px solid rgba(251,191,36,.35); color:#FDE7A8; }
.alert b { color:#FFE9B0; }

/* ---- checklist ---- */
.req { display:grid; grid-template-columns:150px 1fr; gap:16px; align-items:start; padding:15px 18px; margin-bottom:10px;
       border-radius:16px; background:rgba(255,255,255,.04); border:1px solid var(--line); }
.req .t { font-weight:600; font-size:.98rem; }
.req .m { color:var(--muted); font-size:.82rem; margin-top:4px; }
.req .e { margin-top:9px; padding:9px 13px; font-size:.87rem; line-height:1.5; color:#D5DAF5;
          background:rgba(255,255,255,.05); border-left:3px solid var(--purple); border-radius:6px; }
.fact-v { font-size:2rem; font-weight:800; letter-spacing:-.02em; margin:0 0 12px; }
.fact-r { color:var(--muted); font-size:.88rem; margin-top:12px; line-height:1.5; }

/* ---- Streamlit widgets ---- */
.stTextArea textarea { background:rgba(255,255,255,.045); border:1px solid rgba(255,255,255,.12); border-radius:16px;
                       color:var(--text); font-size:.96rem; line-height:1.55; }
.stTextArea textarea:focus { border-color:var(--purple); box-shadow:0 0 0 2px rgba(139,92,246,.28); }
.stTextArea label, .stFileUploader label { color:var(--muted) !important; }
[data-testid="stFileUploaderDropzone"] { background:rgba(139,92,246,.10); border:2px dashed rgba(167,139,250,.6);
                                         border-radius:22px; padding:30px 20px; }
[data-testid="stFileUploaderDropzone"] button { background:var(--purple); color:#fff; border:0; border-radius:12px; font-weight:600; }
.stTabs [data-baseweb="tab-list"] { gap:6px; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] { height:44px; padding:0 18px; font-weight:600; color:var(--muted); }
.stTabs [aria-selected="true"] { color:#fff; }
.stTabs [data-baseweb="tab-highlight"] { background-color:var(--purple); }
.stButton > button, .stDownloadButton > button { border-radius:12px; font-weight:600; border:1px solid var(--line);
                                                 background:rgba(255,255,255,.05); color:var(--text); }
.stButton > button:hover, .stDownloadButton > button:hover { border-color:var(--purple2); color:#fff; }
.stButton > button[kind="primary"] { background:linear-gradient(90deg,#7C5CFF,#8B5CF6); border:0; color:#fff;
                                     padding:.85rem 1.4rem; font-size:1.05rem; border-radius:16px;
                                     box-shadow:0 10px 30px rgba(139,92,246,.42); }
.stButton > button[kind="primary"]:hover { filter:brightness(1.1); color:#fff; }
div[data-testid="stExpander"] { background:rgba(255,255,255,.03); border:1px solid var(--line); border-radius:16px; }

@media (max-width:900px){
  .kpis { grid-template-columns:repeat(2,1fr); }
  .gauges { grid-template-columns:1fr; }
  .req { grid-template-columns:1fr; gap:8px; }
  .hero h1 { font-size:2.1rem; }
}
</style>
"""

TIERS = {
    "suitable": {"label": "Suitable", "kind": "good", "color": "#34D399"},
    "partial": {"label": "Partially Suitable", "kind": "warn", "color": "#FBBF24"},
    "unsuitable": {"label": "Unsuitable", "kind": "bad", "color": "#F87171"},
}
DEGREES = {1: "Diploma", 2: "Bachelor's", 3: "Master's", 4: "PhD"}

SAMPLES = {
    "Strong fit": {
        "jd": (
            "Data Analyst\n\nRequired:\n- 2+ years of experience in data analysis\n"
            "- Strong Python and SQL skills\n- Experience with pandas and data visualization\n"
            "- Bachelor's degree in Computer Science, Statistics or a related field\n\n"
            "Preferred:\n- Experience with Tableau or Power BI\n- Knowledge of machine learning basics"
        ),
        "resume": (
            "Asha Verma\nB.Tech in Computer Science, 2021\n\nExperience\n"
            "Data Analyst, Finlytics (2021 - 2024), 3 years\n"
            "- Built SQL pipelines and automated reports using Python and pandas\n"
            "- Created Tableau dashboards used by 40+ stakeholders\n"
            "- Trained a churn model with scikit-learn\n\nSkills: Python, SQL, pandas, Tableau, machine learning"
        ),
    },
    "Weak fit": {
        "jd": (
            "Senior Backend Engineer\n\nMust have:\n- 5+ years of backend development\n"
            "- Java or Go, microservices, Kubernetes\n- Master's degree preferred\n\n"
            "Nice to have:\n- Experience with AWS"
        ),
        "resume": (
            "Ravi Kumar\nB.Com, 2024\n\nInternship\nMarketing intern (3 months)\n"
            "- Managed social media posts and Excel trackers\n\nSkills: Excel, communication, Canva"
        ),
    },
}


# ----------------------------------------------------------------------------
# Generic helpers
# ----------------------------------------------------------------------------
def esc(x: Any) -> str:
    return html.escape(str(x), quote=True)


def h(markup: str) -> str:
    """Remove indentation and newlines so Streamlit never treats the HTML as a markdown code block."""
    return "".join(line.strip() for line in markup.splitlines())


@contextmanager
def guard(label: str):
    """Any failure inside the block becomes a small warning instead of a crashed page."""
    try:
        yield
    except Exception as exc:  # noqa: BLE001
        st.warning(f"Could not display {label} ({type(exc).__name__}: {exc}). The rest of the result is unaffected.")


def pct(p: float, decimals: int = 0) -> str:
    """Format a 0-100 value without letting 99.98 round up to a misleading 100."""
    if p < 100 and round(p, decimals) >= 100:
        p = int(p * 10) / 10 if decimals == 0 else int(p * 10 ** decimals) / 10 ** decimals
        return f"{p:.1f}"
    return f"{p:.{decimals}f}"


def to_float(x: Any) -> float | None:
    if x is None or isinstance(x, bool):
        return None
    try:
        f = float(str(x).replace("%", "").strip())
    except (TypeError, ValueError):
        return None
    return None if f != f else f  # NaN -> None


def find(d: Any, *names: str, default: Any = None) -> Any:
    if not isinstance(d, dict):
        return default
    low = {str(k).lower(): v for k, v in d.items()}
    for n in names:
        if n in low and low[n] is not None:
            return low[n]
    for v in d.values():
        if isinstance(v, dict):
            r = find(v, *names, default=None)
            if r is not None:
                return r
    return default


def as_list(x: Any) -> list[str]:
    if x is None:
        return []
    if isinstance(x, str):
        return [x] if x.strip() else []
    if isinstance(x, dict):
        return [str(k) for k in x.keys()]
    try:
        items = list(x)
    except TypeError:
        return [str(x)]
    out: list[str] = []
    for item in items:
        if isinstance(item, dict):
            item = find(item, "skill", "requirement", "name", "text", default=str(item))
        out.append(str(item))
    return out


def dedupe(items: list[str]) -> list[str]:
    seen, out = set(), []
    for i in items:
        s = str(i).strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out


def is_number_like(s: str) -> bool:
    return bool(re.fullmatch(r"\d+(\.\d+)?", str(s).strip()))


def tier_of(label: Any, score: float | None) -> str:
    t = str(label or "").lower()
    if any(k in t for k in ("unsuit", "not suit", "poor", "no fit", "reject")):
        return "unsuitable"
    if any(k in t for k in ("partial", "potential")):
        return "partial"
    if any(k in t for k in ("suitable", "good", "strong")):
        return "suitable"
    if score is None:
        return "partial"
    return "suitable" if score >= 70 else "partial" if score >= 40 else "unsuitable"


def status_kind(s: Any) -> str:
    t = str(s or "").lower()
    if any(k in t for k in ("contrad", "unmet", "not met", "fail", "mismatch")):
        return "bad"
    if any(k in t for k in ("not mention", "unknown", "missing", "absent", "not found", "unclear")):
        return "warn"
    if any(k in t for k in ("demonstrat", "met", "satisf", "pass", "match")):
        return "good"
    if "mention" in t:
        return "info"
    return "neutral"


def _json_default(o: Any) -> Any:
    if hasattr(o, "item") and callable(o.item):
        try:
            return o.item()
        except Exception:  # noqa: BLE001
            pass
    if hasattr(o, "tolist"):
        return o.tolist()
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        return dataclasses.asdict(o)
    if isinstance(o, (set, tuple, frozenset)):
        return list(o)
    return str(o)


def coerce_result(res: Any) -> dict:
    """Turn whatever predict() returned into a plain JSON-safe dict."""
    if isinstance(res, dict):
        obj = res
    elif dataclasses.is_dataclass(res) and not isinstance(res, type):
        obj = dataclasses.asdict(res)
    else:
        obj = None
        for m in ("model_dump", "dict", "_asdict", "to_dict"):
            fn = getattr(res, m, None)
            if callable(fn):
                try:
                    obj = fn()
                    break
                except Exception:  # noqa: BLE001
                    continue
        if obj is None:
            obj = vars(res) if hasattr(res, "__dict__") else {"result": res}
    return json.loads(json.dumps(obj, default=_json_default))


# ----------------------------------------------------------------------------
# Input handling
# ----------------------------------------------------------------------------
def _pdf_text(data: bytes) -> str:
    try:
        from pypdf import PdfReader

        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    except ImportError:
        pass
    try:
        import fitz  # PyMuPDF

        with fitz.open(stream=data, filetype="pdf") as doc:
            return "\n".join(p.get_text() for p in doc)
    except ImportError as exc:
        raise RuntimeError("No PDF library found. Run: pip install pypdf") from exc


def _docx_text(data: bytes) -> str:
    try:
        import docx

        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for table in d.tables:
            for row in table.rows:
                parts.extend(c.text for c in row.cells)
        return "\n".join(parts)
    except ImportError:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        return html.unescape(re.sub(r"<[^>]+>", "", xml.replace("</w:p>", "\n")))


def read_upload(uploaded) -> str:
    data = uploaded.getvalue()
    name = uploaded.name.lower()
    if name.endswith(".pdf"):
        return _pdf_text(data)
    if name.endswith(".docx"):
        return _docx_text(data)
    return data.decode("utf-8", errors="ignore")


def resolve_input(uploaded, pasted: str, label: str) -> tuple[str, str, str | None]:
    """Return (text, source, error). An uploaded file wins over pasted text."""
    if uploaded is not None:
        try:
            text = read_upload(uploaded).strip()
        except Exception as exc:  # noqa: BLE001
            return "", "", f"Could not read the {label} file ({uploaded.name}): {exc}"
        if len(text) < 30:
            return "", "", (
                f"The {label} file ({uploaded.name}) has almost no readable text. "
                "It may be a scanned image, so paste the text instead."
            )
        return text, uploaded.name, None
    text = (pasted or "").strip()
    if not text:
        return "", "", f"Add the {label}: upload a file or paste the text."
    return text, "pasted text", None


# ----------------------------------------------------------------------------
# Backend discovery + call (tolerant of different module / function names)
# ----------------------------------------------------------------------------
MODULES = ["src.predict", "predict", "src.predictor", "src.smarthire.predictor", "src.model", "model"]
FUNCS = ["predict", "predict_candidate", "predict_suitability", "analyze_candidate", "analyse_candidate",
         "analyze", "analyse", "evaluate_candidate", "match_candidate", "score_candidate"]


def load_backend():
    errors: list[str] = []
    for mod_name in MODULES:
        try:
            mod = importlib.import_module(mod_name)
        except ModuleNotFoundError as exc:
            # Missing project module is expected for some candidates; a missing *dependency* is not.
            if exc.name and exc.name.split(".")[0] not in mod_name.split("."):
                errors.append(f"{mod_name}: needs the package '{exc.name}'. Run: pip install {exc.name}")
            continue
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{mod_name}: {type(exc).__name__}: {exc}")
            continue
        for fn_name in FUNCS:
            fn = getattr(mod, fn_name, None)
            if callable(fn):
                return fn, f"{mod_name}.{fn_name}", errors
    raise RuntimeError(
        "Could not find the prediction function. Expected `predict(resume, job_description)` in src/predict.py."
        + ("\n\nProblems found while importing:\n- " + "\n- ".join(errors) if errors else "")
    )


def call_backend(resume: str, jd: str) -> tuple[dict, str]:
    fn, where, _ = load_backend()
    sig = None
    bound = True
    try:
        sig = inspect.signature(fn)
        sig.bind(resume, jd)
    except TypeError:
        bound = False  # parameters are not (resume, jd) positionally
    except ValueError:
        sig = None  # signature not introspectable; just try positional
    if bound:
        res = fn(resume, jd)
    else:
        kwargs: dict[str, str] = {}
        for name in sig.parameters:
            low = name.lower()
            if any(k in low for k in ("resume", "cv", "candidate")):
                kwargs[name] = resume
            elif any(k in low for k in ("job", "jd", "description", "posting")):
                kwargs[name] = jd
        res = fn(**kwargs)
    return coerce_result(res), where


# ----------------------------------------------------------------------------
# Result normalisation
# ----------------------------------------------------------------------------
def normalise_rows(raw_rows: Any) -> list[dict]:
    rows, seen = [], set()
    if not isinstance(raw_rows, list):
        return rows
    for r in raw_rows:
        if not isinstance(r, dict):
            continue
        row = {
            "requirement": str(find(r, "requirement", "text", "skill", "name", default="")).strip(),
            "type": str(find(r, "type", "category", default="")).strip(),
            "importance": str(find(r, "importance", "priority", "level", default="")).strip(),
            "status": str(find(r, "status", "result", "assessment", default="Unknown")).strip(),
            "evidence": str(find(r, "evidence", "matched_text", "resume_sentence", "best_match", "match", default="")).strip(),
        }
        key = (row["requirement"].lower(), row["type"], row["importance"], row["status"].lower())
        if row["requirement"] and key not in seen:
            seen.add(key)
            rows.append(row)
    return rows


def assessment(res: dict, key_names: tuple, value_names: tuple, required_names: tuple) -> dict:
    raw = find(res, *key_names)
    status, evidence, value = None, "", None
    if isinstance(raw, dict):
        status = find(raw, "status", "assessment", "result")
        evidence = find(raw, "evidence", "detail", "details", "explanation", default="") or ""
        value = find(raw, "years", "value", "level", "resume_years", "resume_level", "candidate")
    elif isinstance(raw, str):
        status = raw
    elif isinstance(raw, (int, float)):
        value = raw
    if value is None:
        value = find(res, *value_names)
    return {"status": status, "evidence": str(evidence), "value": value, "required": find(res, *required_names)}


def normalise(res: dict) -> dict:
    score = to_float(find(res, "matching_score", "score", "match_score", "suitability_score"))
    if score is not None and 0 <= score <= 1:
        score *= 100
    label_raw = find(res, "suitability", "label", "classification", "prediction")
    if isinstance(label_raw, (dict, list)):
        label_raw = None
    tier = tier_of(label_raw, score)

    probs_raw = find(res, "class_probabilities", "probabilities", "prediction_breakdown", "probs", "breakdown")
    probs: dict[str, float] = {}
    if isinstance(probs_raw, dict):
        for k, v in probs_raw.items():
            val = to_float(v)
            if val is not None:
                probs[tier_of(k, None)] = val
    elif isinstance(probs_raw, (list, tuple)) and len(probs_raw) == 3:
        vals = [to_float(v) for v in probs_raw]
        if all(v is not None for v in vals):
            probs = dict(zip(("unsuitable", "partial", "suitable"), vals))
    if probs and max(probs.values()) <= 1.0001:
        probs = {k: v * 100 for k, v in probs.items()}

    conf_raw = find(res, "confidence", "model_probability", "probability", "top_probability")
    conf_num = to_float(conf_raw)
    if conf_num is not None and conf_num <= 1:
        conf_num *= 100
    if conf_num is None and probs:
        conf_num = max(probs.values())
    conf_text = str(conf_raw) if conf_raw is not None and conf_num is None and not isinstance(conf_raw, (dict, list)) else None

    rows = normalise_rows(find(res, "requirement_analysis", "detailed_requirements", "requirements", "checklist", "requirement_checklist"))
    demonstrated = dedupe(as_list(find(res, "demonstrated_skills", "matched_skills", "met_requirements", default=[])))
    mentioned = dedupe(as_list(find(res, "mentioned_skills", "mentioned_only", default=[])))
    missing = dedupe(as_list(find(res, "missing_mandatory_requirements", "missing_requirements", "missing_mandatory", default=[])))
    unmentioned = dedupe(as_list(find(res, "uncertain_or_unmentioned", "not_mentioned", default=[])))

    contra_raw = dedupe(as_list(find(res, "contradicted_requirements", "contradicted", default=[])))
    contra = [c for c in contra_raw if not is_number_like(c)]
    for r in rows:
        if status_kind(r["status"]) == "bad":
            contra.append(r["requirement"] + (f' ({r["type"]})' if r["type"] else ""))
    if not contra and contra_raw:
        contra = [f"Numeric requirement not met (value {c})" for c in contra_raw]

    return {
        "score": score,
        "label_raw": label_raw,
        "tier": tier,
        "probs": probs,
        "conf_num": conf_num,
        "conf_text": conf_text,
        "rows": rows,
        "demonstrated": demonstrated,
        "mentioned": mentioned,
        "missing": missing,
        "unmentioned": unmentioned,
        "contradicted": dedupe(contra),
        "experience": assessment(
            res, ("experience_assessment", "experience"),
            ("resume_experience", "experience_years", "resume_years", "years_of_experience"),
            ("required_years", "jd_years", "required_experience", "jd_experience", "min_years"),
        ),
        "education": assessment(
            res, ("qualification_assessment", "education_assessment", "degree_assessment", "education"),
            ("degree_level", "resume_degree", "resume_degree_level", "degree"),
            ("required_degree", "jd_degree", "required_degree_level", "jd_degree_level"),
        ),
        "explanation": find(res, "explanation", "reasoning", "summary"),
        "version": find(res, "model_version", "version"),
        "error": find(res, "error"),
    }


def fmt_years(v: Any) -> str:
    f = to_float(v)
    if f is None:
        return str(v) if v and not isinstance(v, (dict, list)) else "Not stated"
    return f"{f:g} yrs (about {round(f * 12)} months)" if f < 1 else f"{f:g} years"


def fmt_degree(v: Any) -> str:
    f = to_float(v)
    if f is None:
        return str(v) if v and not isinstance(v, (dict, list)) else "Not stated"
    if int(f) in DEGREES:
        return f"{DEGREES[int(f)]}"
    return "Not stated" if f == 0 else f"Level {f:g}"


def counts_from(n: dict) -> dict[str, int]:
    c = {"good": 0, "info": 0, "warn": 0, "bad": 0}
    for r in n["rows"]:
        k = status_kind(r["status"])
        if k in c:
            c[k] += 1
    if not n["rows"]:
        c = {"good": len(n["demonstrated"]), "info": len(n["mentioned"]),
             "warn": len(n["missing"]), "bad": len(n["contradicted"])}
    return c


# ----------------------------------------------------------------------------
# HTML builders
# ----------------------------------------------------------------------------
def gauge_img(value: float | None, color: str) -> str:
    """Semicircle gauge drawn as an inline SVG image (works without HTML sanitiser surprises)."""
    arc = 251.327
    path = 'd="M20 100 A80 80 0 0 1 180 100" fill="none" stroke-width="16" stroke-linecap="round"'
    fill = ""
    if value is not None and value >= 0.5:
        p = max(0.0, min(100.0, value))
        fill = f'<path {path} stroke="{color}" stroke-dasharray="{p / 100 * arc:.1f} {arc:.1f}"/>'
    text = "n/a" if value is None else pct(value) + "%"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 116" width="200" height="116">'
        f'<path {path} stroke="#FFFFFF" stroke-opacity="0.16"/>{fill}'
        '<text x="100" y="95" text-anchor="middle" font-family="Inter,Helvetica,Arial,sans-serif" '
        f'font-size="34" font-weight="800" fill="#F4F6FF">{text}</text></svg>'
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="gauge-img" alt="" src="data:image/svg+xml;base64,{b64}"/>'


def kpi(icon: str, label: str, value: str, badge: str, kind: str, sub: str = "") -> str:
    sub_html = f'<div class="sub">{esc(sub)}</div>' if sub else ""
    return (f'<div class="kpi"><div class="ic">{icon}</div><div class="k">{esc(label)}</div>'
            f'<div class="v">{esc(value)}</div><span class="badge {kind}">{esc(badge)}</span>{sub_html}</div>')


def pills(items: list[str], kind: str, empty: str) -> str:
    if not items:
        return f'<div class="empty">{esc(empty)}</div>'
    return "".join(f'<span class="pill {kind}">{esc(i)}</span>' for i in items)


def segments(counts: dict[str, int]) -> str:
    total = sum(counts.values())
    names = [("good", "Met or demonstrated"), ("info", "Mentioned only"),
             ("warn", "Not mentioned"), ("bad", "Contradicted")]
    legend = "".join(f'<div class="lg"><i class="dot {k}"></i>{label}<b>{counts[k]}</b></div>' for k, label in names)
    if total == 0:
        return f'<div class="empty">No requirements were returned.</div>{legend}'
    bar = "".join(f'<div class="seg {k}" style="flex:{counts[k]}"></div>' for k, _ in names if counts[k])
    return f'<div class="segs">{bar}</div>{legend}'


def donut(probs: dict[str, float]) -> str:
    order = [("suitable", "Suitable"), ("partial", "Partially Suitable"), ("unsuitable", "Unsuitable")]
    total = sum(max(0.0, probs.get(k, 0.0)) for k, _ in order) or 1.0
    stops, acc = [], 0.0
    for k, _ in order:
        share = max(0.0, probs.get(k, 0.0)) / total * 100
        if share > 0:
            stops.append(f'{TIERS[k]["color"]} {acc:.2f}% {acc + share:.2f}%')
            acc += share
    top_key = max(order, key=lambda kv: probs.get(kv[0], 0.0))[0]
    top_val = probs.get(top_key, 0.0)
    legend = "".join(
        f'<div class="lg"><i class="dot" style="background:{TIERS[k]["color"]}"></i>{name}<b>{pct(probs.get(k, 0.0), 1)}%</b></div>'
        for k, name in order
    )
    return (f'<div class="donut-wrap"><div class="donut" style="background:conic-gradient({", ".join(stops)})">'
            f'<div class="c"><b>{pct(top_val)}%</b><span>top class</span></div></div>'
            f'<div class="donut-legend">{legend}</div></div>')


def req_rows(rows: list[dict]) -> str:
    if not rows:
        return '<div class="empty">The backend did not return a requirement checklist.</div>'
    out = []
    for r in rows:
        meta = " / ".join(x for x in (r["importance"], r["type"]) if x)
        ev = f'<div class="e">{esc(r["evidence"])}</div>' if r["evidence"] else ""
        out.append(
            f'<div class="req"><div><span class="badge {status_kind(r["status"])}">{esc(r["status"])}</span></div>'
            f'<div><div class="t">{esc(r["requirement"])}</div><div class="m">{esc(meta)}</div>{ev}</div></div>'
        )
    return "".join(out)


def fact_card(title: str, value: str, a: dict, required: str | None) -> str:
    status = a["status"] or "Unknown"
    kind = status_kind(status)
    bits = [f'<h4>{esc(title)}</h4><div class="fact-v">{esc(value)}</div><span class="badge {kind}">{esc(status)}</span>']
    if required:
        bits.append(f'<div class="fact-r">The job asks for: {esc(required)}</div>')
    if a["evidence"]:
        bits.append(f'<div class="fact-r">{esc(a["evidence"])}</div>')
    if kind == "warn":
        bits.append('<div class="fact-r">Not stated in the resume. That is unknown, not a confirmed mismatch.</div>')
    return '<div class="card">' + "".join(bits) + "</div>"


# ----------------------------------------------------------------------------
# State
# ----------------------------------------------------------------------------
for key, default in (("nonce", 0), ("resume_text", ""), ("jd_text", "")):
    st.session_state.setdefault(key, default)


def load_sample(name: str) -> None:
    st.session_state["resume_text"] = SAMPLES[name]["resume"]
    st.session_state["jd_text"] = SAMPLES[name]["jd"]
    st.session_state["nonce"] += 1  # new uploader keys, so old files do not override the sample
    st.session_state.pop("outcome", None)


def clear_all() -> None:
    st.session_state["resume_text"] = ""
    st.session_state["jd_text"] = ""
    st.session_state["nonce"] += 1
    st.session_state.pop("outcome", None)


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------
st.markdown(CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand"><div class="logo">🎯</div><div class="name">SmartHire</div></div>', unsafe_allow_html=True)
    st.caption("Resume and job fit, with evidence.")
    st.markdown('<div class="side-h">Quick start</div>', unsafe_allow_html=True)
    st.button("Load a strong-fit example", on_click=load_sample, args=("Strong fit",), use_container_width=True)
    st.button("Load a weak-fit example", on_click=load_sample, args=("Weak fit",), use_container_width=True)
    st.button("Clear everything", on_click=clear_all, use_container_width=True)
    st.markdown('<div class="side-h">How to read the result</div>', unsafe_allow_html=True)
    st.markdown(
        h("""
        <div class="legend-row"><i class="dot good"></i><div><b>Met</b> The resume shows evidence for the requirement.</div></div>
        <div class="legend-row"><i class="dot info"></i><div><b>Mentioned</b> The skill appears, but with no supporting context.</div></div>
        <div class="legend-row"><i class="dot warn"></i><div><b>Not mentioned</b> No evidence found. This is unknown, not a failure.</div></div>
        <div class="legend-row"><i class="dot bad"></i><div><b>Contradicted</b> The resume states something that fails the requirement.</div></div>
        """),
        unsafe_allow_html=True,
    )
    st.caption("The score is a model-based ranking index, not the probability of being hired. "
               "SmartHire supports a human reviewer and must not be the only basis for a decision.")

st.markdown(
    h("""
    <div class="hero">
      <div class="logo-c">🎯</div>
      <h1>SmartHire</h1>
      <p>Upload a resume and paste a job description. Every requirement is checked against the resume and marked as met, not mentioned or contradicted, so you can see exactly why a score was given.</p>
    </div>
    """),
    unsafe_allow_html=True,
)
st.write("")

nn = st.session_state["nonce"]
left, right = st.columns(2, gap="large")
with left:
    st.markdown('<div class="lbl">Upload your resume</div>', unsafe_allow_html=True)
    resume_file = st.file_uploader("Resume file (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"], key=f"resume_file_{nn}")
    st.text_area("Or paste the resume text", key="resume_text", height=130, placeholder="Paste the resume here...")
with right:
    st.markdown('<div class="lbl">Job description</div>', unsafe_allow_html=True)
    st.text_area("Job description text", key="jd_text", height=300, placeholder="Paste the job description here...",
                 label_visibility="collapsed")
    st.markdown('<div class="hint">The more detailed the job description, the more accurate the match.</div>', unsafe_allow_html=True)
    with st.expander("Upload the job description as a file instead"):
        jd_file = st.file_uploader("Job description file", type=["pdf", "docx", "txt"], key=f"jd_file_{nn}",
                                   label_visibility="collapsed")

st.write("")
_, mid, _ = st.columns([1.2, 1, 1.2])
with mid:
    go = st.button("Analyze match  →", type="primary", use_container_width=True)
st.markdown('<div class="hint" style="text-align:center">If you both upload and paste, the uploaded file is used. '
            'No files handy? Load an example from the sidebar.</div>', unsafe_allow_html=True)

if go:
    resume_text, r_src, r_err = resolve_input(resume_file, st.session_state.get("resume_text", ""), "resume")
    jd_text, j_src, j_err = resolve_input(jd_file, st.session_state.get("jd_text", ""), "job description")
    problems = [e for e in (r_err, j_err) if e]
    if problems:
        st.session_state.pop("outcome", None)
        for p in problems:
            st.error(p)
    else:
        with st.spinner("Comparing the resume with each requirement..."):
            t0 = time.perf_counter()
            try:
                result, where = call_backend(resume_text, jd_text)
                st.session_state["outcome"] = {"raw": result, "where": where, "seconds": time.perf_counter() - t0,
                                               "r_src": r_src, "j_src": j_src}
            except Exception as exc:  # noqa: BLE001
                st.session_state["outcome"] = {"crash": f"{type(exc).__name__}: {exc}", "trace": traceback.format_exc()}

outcome = st.session_state.get("outcome")

if outcome:
    if "crash" in outcome:
        st.markdown('<div class="sec">Result</div>', unsafe_allow_html=True)
        st.error("The analysis could not run. Fix the problem below and try again.")
        st.code(outcome["crash"])
        with st.expander("Full technical trace"):
            st.code(outcome["trace"])
    else:
        raw = outcome["raw"]
        try:
            n = normalise(raw)
        except Exception as exc:  # noqa: BLE001
            n = None
            st.markdown('<div class="sec">Result</div>', unsafe_allow_html=True)
            st.warning(f"The result had an unexpected shape ({type(exc).__name__}: {exc}). Showing the raw output instead.")
            st.json(raw)

        if n is not None:
            st.markdown('<div class="sec">Candidate overview</div>', unsafe_allow_html=True)
            st.caption(f"Resume: {outcome['r_src']}   |   Job description: {outcome['j_src']}   |   "
                       f"Analysed in {outcome['seconds']:.1f} s")
            if n["error"]:
                st.warning(f"The backend reported a problem with the input: {n['error']}")

            counts = counts_from(n)
            tier = TIERS[n["tier"]]
            ex, ed = n["experience"], n["education"]

            with guard("the summary cards"):
                skills_found = len(n["demonstrated"]) + len(n["mentioned"])
                cards = [
                    kpi("🎯", "Suitability", tier["label"], f'Score {pct(n["score"])} / 100' if n["score"] is not None else "No score", tier["kind"],
                        f'Model class: {n["label_raw"]}' if n["label_raw"] and str(n["label_raw"]) != tier["label"] else ""),
                    kpi("⏱", "Experience found", fmt_years(ex["value"]), str(ex["status"] or "Unknown"), status_kind(ex["status"])),
                    kpi("🎓", "Highest degree found", fmt_degree(ed["value"]), str(ed["status"] or "Unknown"), status_kind(ed["status"])),
                    kpi("🧠", "Skills found", str(skills_found), f'{len(n["missing"])} missing mandatory', "bad" if n["missing"] else "good"),
                ]
                st.markdown(f'<div class="kpis">{"".join(cards)}</div>', unsafe_allow_html=True)

            with guard("the consistency check"):
                if n["tier"] == "suitable" and (n["contradicted"] or n["missing"]):
                    bits = []
                    if n["contradicted"]:
                        bits.append(f'{len(n["contradicted"])} contradicted requirement(s)')
                    if n["missing"]:
                        bits.append(f'{len(n["missing"])} missing mandatory requirement(s)')
                    st.markdown(h(f'<div class="alert"><div><b>Review before relying on this score.</b> The verdict is '
                                  f'"Suitable", but the checklist shows {" and ".join(bits)}. The model may be overconfident.</div></div>'),
                                unsafe_allow_html=True)
                elif n["tier"] == "unsuitable" and n["rows"] and not n["contradicted"] and not n["missing"]:
                    st.markdown(h('<div class="alert"><div><b>Review before relying on this score.</b> The verdict is '
                                  '"Unsuitable", but no contradicted or missing mandatory requirement was found.</div></div>'),
                                unsafe_allow_html=True)

            st.write("")
            with guard("the gauges"):
                mand = [r for r in n["rows"] if any(w in r["importance"].lower() for w in ("mandatory", "required", "must"))] or n["rows"]
                met_pct = (sum(1 for r in mand if status_kind(r["status"]) == "good") / len(mand) * 100) if mand else None
                gauges = [
                    (n["score"], "Match score", tier["label"], tier["color"]),
                    (met_pct, "Requirements met", f"{len(mand)} checked" if mand else "No checklist", "#8B5CF6"),
                    (n["conf_num"], "Model confidence", "Not a hiring probability", "#3B82F6"),
                ]
                cells = "".join(
                    f'<div class="gauge">{gauge_img(p, c)}<div class="g-label">{esc(lbl)}</div><div class="g-sub">{esc(sub)}</div></div>'
                    for p, lbl, sub, c in gauges
                )
                st.markdown(f'<div class="card"><h4>Score breakdown</h4><div class="gauges">{cells}</div></div>', unsafe_allow_html=True)

            st.write("")
            c1, c2 = st.columns(2, gap="large")
            with c1:
                with guard("skill signals"):
                    html_ = ('<div class="card"><h4>Candidate signals</h4>'
                             + pills(n["demonstrated"], "good", "No skill was backed by clear evidence.")
                             + pills(n["mentioned"], "info", "") + "</div>")
                    st.markdown(html_, unsafe_allow_html=True)
            with c2:
                with guard("requirement coverage"):
                    st.markdown(f'<div class="card"><h4>Requirement coverage</h4>{segments(counts)}</div>', unsafe_allow_html=True)

            st.write("")
            c3, c4 = st.columns(2, gap="large")
            with c3:
                with guard("gaps"):
                    body = ('<div class="card"><h4>Gaps to review</h4>'
                            '<div class="hint" style="margin:0 0 10px">Missing mandatory</div>'
                            + pills(n["missing"], "warn", "No mandatory requirement is missing.")
                            + '<div class="hint" style="margin:8px 0 10px">Contradicted</div>'
                            + pills(n["contradicted"], "bad", "Nothing in the resume contradicts the requirements.")
                            + '<div class="note">Missing means no evidence was found. It is not a confirmed mismatch.</div></div>')
                    st.markdown(body, unsafe_allow_html=True)
            with c4:
                with guard("the model vote"):
                    if n["probs"]:
                        st.markdown(f'<div class="card"><h4>How the model split its vote</h4>{donut(n["probs"])}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="card"><h4>How the model split its vote</h4>'
                                    '<div class="empty">No class probabilities were returned.</div></div>', unsafe_allow_html=True)

            st.write("")
            t1, t2, t3, t4 = st.tabs(["Requirement checklist", "Experience and education", "Explanation", "Raw output"])
            with t1:
                with guard("the checklist"):
                    if n["rows"]:
                        statuses = sorted({r["status"] for r in n["rows"]})
                        picked = st.multiselect("Show statuses", statuses, default=statuses)
                        st.markdown(h(req_rows([r for r in n["rows"] if r["status"] in picked])), unsafe_allow_html=True)
                    else:
                        st.markdown(req_rows([]), unsafe_allow_html=True)
            with t2:
                with guard("experience and education"):
                    a, b = st.columns(2, gap="large")
                    req_y = None
                    if to_float(ex["required"]) is not None:
                        req_y = f'{to_float(ex["required"]):g}+ years'
                    elif ex["required"] and not isinstance(ex["required"], (dict, list)):
                        req_y = str(ex["required"])
                    req_d = fmt_degree(ed["required"]) if ed["required"] is not None and not isinstance(ed["required"], (dict, list)) else None
                    with a:
                        st.markdown(h(fact_card("Experience assessment", fmt_years(ex["value"]), ex, req_y)), unsafe_allow_html=True)
                    with b:
                        st.markdown(h(fact_card("Qualification assessment", fmt_degree(ed["value"]), ed, req_d)), unsafe_allow_html=True)
            with t3:
                with guard("the explanation"):
                    expl = n["explanation"]
                    if isinstance(expl, (list, tuple)):
                        expl = "\n".join(f"- {x}" for x in expl)
                    if expl:
                        st.markdown("#### Why this result")
                        st.markdown(str(expl))
                    tot = sum(counts.values())
                    if n["rows"]:
                        st.info(f'{len(n["rows"])} requirements were extracted from the job description. '
                                f'{counts["good"]} are met or demonstrated, {counts["info"]} are only mentioned, '
                                f'{counts["warn"]} are not mentioned in the resume, and {counts["bad"]} are contradicted by it.')
                    elif not expl and tot == 0:
                        st.markdown('<div class="empty">The backend did not return an explanation.</div>', unsafe_allow_html=True)
            with t4:
                with guard("the raw output"):
                    st.caption(f"Backend: {outcome['where']}" + (f"   |   Model version: {n['version']}" if n["version"] else ""))
                    st.json(raw, expanded=False)
                    st.download_button("Download result as JSON", data=json.dumps(raw, indent=2, default=str),
                                       file_name="smarthire_result.json", mime="application/json")

st.markdown('<div class="hint" style="text-align:center;margin-top:44px">SmartHire is a decision-support prototype. '
            'A qualified person must review every result.</div>', unsafe_allow_html=True)