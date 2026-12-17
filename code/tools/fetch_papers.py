"""Fetch open full texts through the Europe PMC REST service (its public interface for programs).

Each paper goes into its own new folder under sources/papers/. Nothing is fetched from publisher sites.
A paper without an open full text is recorded with its abstract only.

  python3 -I code/tools/fetch_papers.py sources/papers name=DOI_or_PMCID ...
"""
import html
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
UA = {"User-Agent": "research-reading-script/1.0"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def to_text(xml):
    s = xml.decode("utf-8", "replace")
    s = re.sub(r"<(title|label)[^>]*>", "\n\n", s)
    s = re.sub(r"</(p|title|sec|caption|abstract|ref|tr|label)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n\s*", "\n\n", s)
    return s.strip() + "\n"


def main():
    out = pathlib.Path(sys.argv[1])
    for item in sys.argv[2:]:
        name, ident = item.split("=", 1)
        folder = out / name
        if folder.exists():
            print(name, "exists, skipped")
            continue
        q = f'PMCID:{ident}' if ident.upper().startswith("PMC") else f'DOI:"{ident}"'
        url = BASE + "search?" + urllib.parse.urlencode({"query": q, "format": "json", "resultType": "core", "pageSize": 5})
        try:
            hits = json.loads(get(url)).get("resultList", {}).get("result", [])
        except Exception as e:  # noqa: BLE001
            print(name, "search failed", e)
            continue
        if not hits:
            print(name, "NOT FOUND for", ident)
            continue
        h = hits[0]
        folder.mkdir(parents=True)
        ref = {k: h.get(k) for k in ("title", "authorString", "pubYear", "doi", "pmid", "pmcid", "source", "id", "isOpenAccess", "inEPMC")}
        ref["journal"] = (h.get("journalInfo") or {}).get("journal", {}).get("title")
        ref["query"] = ident
        (folder / "abstract.txt").write_text((h.get("abstractText") or "") + "\n")
        status = "abstract only"
        for key in ([h["pmcid"]] if h.get("pmcid") else []) + ([f'{h.get("source")}/{h.get("id")}'] if h.get("source") == "PPR" else []):
            try:
                xml = get(BASE + key + "/fullTextXML")
                (folder / "paper.xml").write_bytes(xml)
                (folder / "paper.txt").write_text(to_text(xml))
                status = f"full text, {len(xml)} bytes"
                break
            except Exception as e:  # noqa: BLE001
                status = f"abstract only ({e})"
        ref["status"] = status
        (folder / "ref.json").write_text(json.dumps(ref, indent=1))
        print(name, "|", ref["pubYear"], "|", (ref["title"] or "")[:80], "|", status)
        time.sleep(1)


if __name__ == "__main__":
    main()
