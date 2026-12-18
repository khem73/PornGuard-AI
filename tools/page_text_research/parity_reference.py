"""Python reference implementation mirroring tools/page_text_research JS modules."""

import json
import math
import re
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GUARDIAN = os.path.dirname(os.path.dirname(HERE))

def normalize_unicode(text):
    import unicodedata
    return unicodedata.normalize("NFKC", text)

def normalize_text(text):
    s = normalize_unicode(text)
    s = s.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    # strip html tags
    s = re.sub(r"<[^>]*>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'")
    # urls
    s = re.sub(r"\b(?:https?://|www\.)\S+", " urltoken ", s)
    s = s.lower()
    s = re.sub(r"\s+", " ", s).strip()
    return s

TOKEN_RE = re.compile(r"[\w]+", re.UNICODE)

def tokenize(text, min_len=2, keep_numbers=True, max_tokens=None):
    # Mirror JS: runs of Unicode letters or numbers. Python \w includes underscore; adjust.
    matches = re.findall(r"[\p{L}\p{N}]+", text, flags=re.UNICODE) if False else None
    # Use regex with unicode property via manual: letters/numbers
    import unicodedata
    toks = []
    cur = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch)
        else:
            if cur:
                toks.append("".join(cur))
                cur = []
    if cur:
        toks.append("".join(cur))
    if not keep_numbers:
        toks = [t for t in toks if not t.isdigit()]
    if min_len and min_len > 1:
        toks = [t for t in toks if len(t) >= min_len]
    if max_tokens and len(toks) > max_tokens:
        toks = toks[:max_tokens]
    return toks

def build_vocab(docs, max_vocab=50, min_df=1):
    df = {}
    for doc in docs:
        seen = set(doc)
        for t in seen:
            df[t] = df.get(t, 0) + 1
    cands = [t for t, d in df.items() if d >= min_df]
    cands.sort(key=lambda t: (-df[t], t))
    cands = cands[:max_vocab]
    cands.sort()
    term_to_index = {t: i for i, t in enumerate(cands)}
    return {"terms": cands, "termToIndex": term_to_index, "df": df, "numDocs": len(docs)}

def compute_idf(vocab):
    N = vocab["numDocs"] or 1
    idf = {}
    for t in vocab["terms"]:
        df = vocab["df"].get(t, 0)
        idf[t] = math.log((1 + N) / (1 + df)) + 1
    return idf

def transform(tokens, vocab, idf):
    term_to_index = vocab["termToIndex"]
    counts = {}
    for t in tokens:
        if t in term_to_index:
            counts[t] = counts.get(t, 0) + 1
    total = len(tokens) if tokens else 1
    vec = {}
    for t, c in counts.items():
        idx = term_to_index[t]
        vec[str(idx)] = (c / total) * idf.get(t, 0)
    # JS uses numeric keys (object keys are strings anyway). Compare as string keys.
    return vec

def run():
    fixtures = [
        "Hello, world! 123",
        "Café résumé naïve.",
        "The cat sat on the mat.",
        "Repeated text. Repeated text.",
        "https://example.com/path?q=1",
        "",
        "a   b\nc\td",
    ]
    docs = [tokenize(normalize_text(t)) for t in fixtures]
    vocab = build_vocab(docs, max_vocab=50, min_df=1)
    idf = compute_idf(vocab)
    out = {
        "fixtures": [
            {
                "input": t,
                "normalized": normalize_text(t),
                "tokens": tokenize(normalize_text(t)),
                "vector": transform(tokenize(normalize_text(t)), vocab, idf),
            }
            for t in fixtures
        ],
        "vocab": vocab["terms"],
        "idf": idf,
    }
    # run JS dump
    js_proc = subprocess.run(
        ["bun", "tools/page_text_research/parity_dump.mjs"],
        cwd=GUARDIAN,
        capture_output=True,
        text=False,
    )
    if js_proc.returncode != 0:
        print("JS dump failed:", js_proc.stderr)
        sys.exit(1)
    js_out = json.loads(js_proc.stdout.decode("utf-8"))

    # Compare
    mismatches = []
    # vocab
    if out["vocab"] != js_out["vocab"]:
        mismatches.append(("vocab", out["vocab"], js_out["vocab"]))
    # idf tolerance
    for t in out["idf"]:
        if t in js_out["idf"]:
            if abs(out["idf"][t] - js_out["idf"][t]) > 1e-9:
                mismatches.append(("idf", t, out["idf"][t], js_out["idf"][t]))
    # fixtures
    for i, (a, b) in enumerate(zip(out["fixtures"], js_out["fixtures"])):
        if a["normalized"] != b["normalized"]:
            mismatches.append(("normalized", i, a["normalized"], b["normalized"]))
        if a["tokens"] != b["tokens"]:
            mismatches.append(("tokens", i, a["tokens"], b["tokens"]))
        # vector keys
        if set(a["vector"].keys()) != set(b["vector"].keys()):
            mismatches.append(("vector keys", i, list(a["vector"].keys()), list(b["vector"].keys())))
        for k in a["vector"]:
            if abs(a["vector"][k] - b["vector"][k]) > 1e-9:
                mismatches.append(("vector val", i, k, a["vector"][k], b["vector"][k]))

    if mismatches:
        print("MISMATCHES:")
        for m in mismatches:
            print(m)
        sys.exit(1)
    else:
        print("Parity check: PASS (all fixtures match within tolerance)")

if __name__ == "__main__":
    run()