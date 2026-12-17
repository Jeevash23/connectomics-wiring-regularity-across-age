"""Make manuscript.pdf from manuscript.md. Needs pdflatex on the machine. The converter is fetched into a throwaway
environment, nothing is installed system-wide:

  uv run --no-project --with pypandoc_binary python build_pdf.py

The PDF carries no creator or producer string, no date and no trace of the machine that made it. Version 6 is the posted version.
"""
import pathlib

import pypandoc

HERE = pathlib.Path(__file__).resolve().parent
pypandoc.convert_file(str(HERE / "manuscript.md"), "pdf", outputfile=str(HERE / "manuscript.pdf"),
                      format="markdown+pipe_tables-yaml_metadata_block",
                      extra_args=["--pdf-engine=pdflatex", "-H", str(HERE / "pdf_header.tex"), "-V", "geometry:margin=2.4cm",
                                  "-V", "fontsize=11pt", "-V", "colorlinks=true"])
print("wrote", HERE / "manuscript.pdf")
