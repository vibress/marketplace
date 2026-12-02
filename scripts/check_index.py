"""Review-only extension index. No marketplace execution or publication."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 1024 * 1024

def require(ok, message):
    if not ok:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result

def load(path):
    with path.open("rb") as f:
        raw = f.read(LIMIT + 1)
    require(0 < len(raw) <= LIMIT, "Input size limit")
    return raw

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None

def lint(index):
    require(isinstance(index, dict) and set(index) == {"schemaVersion", "mode", "sources"}, "Invalid index")
    require(type(index["schemaVersion"]) is int and index["schemaVersion"] == 1 and index["mode"] == "review-only", "Unsupported index mode")
    sources = index["sources"]
    require(isinstance(sources, list) and len(sources) == 2, "Expected two catalog sources")
    seen = set()
    for source in sources:
        require(isinstance(source, dict) and set(source) == {"kind", "repository", "revision", "path", "gitBlob"}, "Invalid source")
        kind = source["kind"]
        require(isinstance(kind, str) and kind in ("themes", "plugins") and kind not in seen, "Unknown or duplicate source")
        seen.add(kind)
        require(source["repository"] == "vibress/" + kind and source["path"] == "catalog/" + kind + ".json", "Unexpected source location")
        require(sha(source["revision"]) and sha(source["gitBlob"]), "Expected exact Git identities")
    return sources

def git_blob(data):
    # Git SHA-1 identifies reviewed bytes; it is not a signature or trust root.
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data, usedforsecurity=False).hexdigest()

def summarize(index, snapshots):
    sources = lint(index)
    require(set(snapshots) == {"themes", "plugins"}, "Both snapshots required")
    result = {}
    for source in sources:
        kind = source["kind"]
        raw = snapshots[kind]
        require(0 < len(raw) <= LIMIT and git_blob(raw) == source["gitBlob"], "Catalog snapshot identity mismatch")
        data = parse(raw)
        require(isinstance(data, dict) and type(data.get("schemaVersion")) is int and data["schemaVersion"] == 1, "Unsupported source schema")
        rows = data.get("candidates")
        require(isinstance(rows, list), "Invalid candidate list")
        ids = set()
        for row in rows:
            require(isinstance(row, dict) and row.get("status") == "candidate", "Only unapproved candidates accepted")
            require(isinstance(row.get("id"), str) and isinstance(row.get("version"), str), "Missing candidate identity")
            key = (row["id"], row["version"])
            require(key not in ids, "Duplicate candidate")
            ids.add(key)
        result[kind] = len(ids)
    return {"mode": "review-only", "candidateCounts": result, "installable": 0, "approved": 0}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--themes", type=Path)
    parser.add_argument("--plugins", type=Path)
    args = parser.parse_args()
    try:
        index = parse(load(ROOT / "index/sources.json"))
        sources = lint(index)
        require((args.themes is None) == (args.plugins is None), "Supply both snapshots or neither")
        report = {"mode": "review-only", "sources": len(sources), "snapshotsVerified": False, "installable": 0}
        if args.themes is not None:
            report = summarize(index, {"themes": load(args.themes), "plugins": load(args.plugins)})
        print(json.dumps(report, sort_keys=True))
    except (ValueError, OSError, RecursionError) as error:
        print(f"Extension index check failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
