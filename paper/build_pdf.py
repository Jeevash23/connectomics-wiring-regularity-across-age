"""Make manuscript.pdf from manuscript.md. Needs pdflatex on the machine. The converter is fetched into a throwaway
environment, nothing is installed system-wide:

  uv run --no-project --with pypandoc_binary python build_pdf.py

The PDF carries no creator or producer string, no date and no trace of the machine that made it. Version 9 is the posted version.
"""
import pathlib
import re

import pypandoc

HERE = pathlib.Path(__file__).resolve().parent


def table_widths(text):
    """Give every pipe table column widths that follow its content, so that no heading is split or overlaps. Layout only."""
    lines, out, i = text.split("\n"), [], 0
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and re.fullmatch(r"[|\s:-]+", lines[i + 1]):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [cells(l) for k, l in enumerate(lines[i:j]) if k != 1]
            plain = [[re.sub(r"[*`]", "", c) for c in r] for r in rows]
            n = len(rows[0])
            word = [max(len(w) for r in plain for w in (r[c].split() or [""])) + 2 for c in range(n)]
            full = [max(len(r[c]) for r in plain) + 2 for c in range(n)]
            room, want = max(0, 84 - sum(word)), [min(full[c], 60) - min(word[c], 60) for c in range(n)]
            width = [word[c] + 1 + round(room * max(want[c], 0) / max(1, sum(want))) for c in range(n)]
            out += [lines[i], "|" + "|".join("-" * w for w in width) + "|"] + lines[i + 2:j]
            i = j
        else:
            out.append(lines[i]); i += 1
    return "\n".join(out)


pypandoc.convert_text(table_widths((HERE / "manuscript.md").read_text(encoding="utf-8")), "pdf", outputfile=str(HERE / "manuscript.pdf"),
                      format="markdown+pipe_tables-yaml_metadata_block",
                      extra_args=["--pdf-engine=pdflatex", "-H", str(HERE / "pdf_header.tex"), "-V", "geometry:margin=2.4cm",
                                  "-V", "fontsize=11pt", "-V", "colorlinks=true"])
print("wrote", HERE / "manuscript.pdf")
