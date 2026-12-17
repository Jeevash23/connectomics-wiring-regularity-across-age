"""Second route for papers Europe PMC does not serve as XML: NCBI E-utilities (the public interface
for programs) for author manuscripts in PMC, and plain public files (a thesis chapter on an FTP site).

  python3 -I code/tools/fetch_more.py sources/papers pmc:name=PMCID ... url:name=URL ...
"""
import pathlib
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_papers import UA, to_text  # noqa: E402


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def main():
    out = pathlib.Path(sys.argv[1])
    for item in sys.argv[2:]:
        kind, rest = item.split(":", 1)
        name, ident = rest.split("=", 1)
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        try:
            if kind == "pmc":
                xml = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&rettype=xml&id=" + ident.upper().replace("PMC", ""))
                body = b"<body" in xml
                if body:
                    (folder / "paper.xml").write_bytes(xml)
                    (folder / "paper.txt").write_text(to_text(xml))
                print(name, "|", len(xml), "bytes |", "full text" if body else "no body in the XML (not allowed for download)")
            else:
                data = get(ident)
                fn = folder / ident.rsplit("/", 1)[-1]
                fn.write_bytes(data)
                print(name, "|", len(data), "bytes saved as", fn.name)
        except Exception as e:  # noqa: BLE001
            print(name, "| failed:", e)
        time.sleep(1)


if __name__ == "__main__":
    main()
