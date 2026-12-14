"""Recompute headline tag shares from Anthropic's public interview dataset.

Downloads transcripts.parquet (275 MB, CC BY 4.0) from the Anthropic
Institute download page if not present, then counts analysis tags only.
No transcript text is printed, quoted, or used to identify anyone.

Usage: python3 analyze.py [path-to-transcripts.parquet]
Requires: pyarrow
"""
import collections
import json
import os
import sys
import urllib.request

URL = "https://institute.anthropic.com/your-thoughts-on-ai/download/transcripts.parquet"


def ensure(path):
    if os.path.exists(path) and os.path.getsize(path) > 100_000_000:
        return path
    print(f"downloading {URL} -> {path}")
    urllib.request.urlretrieve(URL, path)
    return path


def main():
    import pyarrow.parquet as pq

    path = ensure(sys.argv[1] if len(sys.argv) > 1 else "transcripts.parquet")
    pf = pq.ParquetFile(path)
    print("rows:", pf.metadata.num_rows)
    print("columns:", pf.schema_arrow.names)

    n = 0
    countries = collections.Counter()
    languages = collections.Counter()
    # tags: list of structs/dicts; discover shape from first batch
    tag_counter = collections.Counter()          # (question, tag) -> interviews
    question_denom = collections.Counter()       # question -> interviews with >=1 tag
    tag_shape_printed = False
    overlaps = collections.Counter()

    for batch in pf.iter_batches(batch_size=2000, columns=["country", "language", "tags"]):
        rows = batch.to_pylist()
        for row in rows:
            n += 1
            countries[row.get("country")] += 1
            languages[row.get("language")] += 1
            tags = row.get("tags") or []
            if tags and not tag_shape_printed:
                print("tag element keys:", sorted(tags[0].keys()) if isinstance(tags[0], dict) else type(tags[0]))
                print("tag element sample (keys/values, no transcript text):",
                      {k: v for k, v in tags[0].items()} if isinstance(tags[0], dict) else tags[0])
                tag_shape_printed = True
            seen_q = set()
            seen_qt = set()
            paths = set()
            for t in tags:
                if isinstance(t, dict):
                    paths.add((t.get("question") or "", " > ".join(str(x) for x in (t.get("path") or []))))
            q_anthropic = "What they'd want Anthropic to do"
            q_hold = "What they won't use AI for, or are uneasy about"
            safety = (q_anthropic, "Develop AI more safely") in paths
            access = (q_anthropic, "Improve access to it") in paths
            if safety and access:
                overlaps["safety_and_access"] += 1
            if safety or access:
                overlaps["safety_or_access"] += 1
            private = (q_hold, "Sharing private and sensitive data") in paths
            act_alone = (q_hold, "Letting AI decide or act alone") in paths
            if private or act_alone:
                overlaps["private_or_act_alone"] += 1
            if private and act_alone:
                overlaps["private_and_act_alone"] += 1
            if not row.get("country"):
                overlaps["missing_country"] += 1

            for t in tags:
                if isinstance(t, dict):
                    q = t.get("question") or ""
                    path = t.get("path") or []
                    label = " > ".join(str(x) for x in path)
                    cat = t.get("list") or ""
                else:
                    q, label, cat = "", str(t), ""
                key = (str(q), str(cat), str(label))
                if key not in seen_qt:
                    tag_counter[key] += 1
                    seen_qt.add(key)
                if q not in seen_q:
                    question_denom[str(q)] += 1
                    seen_q.add(q)

    out = {
        "n_interviews": n,
        "n_countries": len([c for c in countries if c]),
        "top_countries": countries.most_common(15),
        "languages": languages.most_common(10),
        "question_denominators": dict(question_denom),
        "overlaps": dict(overlaps),
        "tags": [
            {"question": q, "category": c, "tag": t, "interviews": v,
             "share_of_all": round(v / n, 4) if n else None}
            for (q, c, t), v in tag_counter.most_common()
        ],
    }
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"n={n} countries={out['n_countries']}")
    print("top countries:", out["top_countries"][:8])
    print("languages:", out["languages"][:5])
    print("question denominators:", out["question_denominators"])
    for row in out["tags"][:40]:
        print(row)
    print("overlaps:", dict(overlaps))
    print("wrote results.json")


if __name__ == "__main__":
    main()
