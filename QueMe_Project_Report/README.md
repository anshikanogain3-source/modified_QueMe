# QueMe MCA Major Project Report (Overleaf)

This is a modular LaTeX source project documenting the implementation in the QueMe repository. Upload this entire folder to Overleaf, set `main.tex` as the Main document, and select pdfLaTeX. The project uses standard Overleaf packages and BibTeX.

## Compile

Run **pdfLaTeX → BibTeX → pdfLaTeX → pdfLaTeX** (Overleaf's Recompile usually performs the required passes automatically). Bibliography style is IEEEtran. If a package is unavailable in a local installation, use a current TeX Live distribution; the Overleaf platform normally includes the required packages.

## Before submission

- Replace `[INSERT ROLL NUMBER]`, `[INSERT SUPERVISOR NAME]`, and `[INSERT ACADEMIC SESSION]` in `preliminary/`.
- Confirm the declaration and certificate wording, required signatures, logo, and prescribed formatting against the official university template. `MCA306 - Major Project Report Format.pdf` was not present in the supplied files during preparation.
- Add genuine, privacy-reviewed screenshots under `figures/screenshots/` and replace the labeled placeholders in `appendices/appendix.tex`. No screenshots were found in the repository.
- Review all source-grounded claims and citations. The report does not claim unrun test results or unmeasured accuracy/performance.
- Recompile and inspect page count, references, figure/table lists, line breaks, and diagram readability.

## Contents

- `main.tex`: document setup, preliminary pages, chapters and bibliography
- `preliminary/`: title page, declaration, certificate, acknowledgement and abstract
- `chapters/`: eleven report chapters
- `appendices/appendix.tex`: API summary, configuration categories, screenshot slots and traceability
- `references.bib`: referenced sources in BibTeX
- `diagrams/`: diagram source organization; the current TikZ diagrams are embedded in Chapter 6 to keep labels/cross-references local
- `figures/`: optional screenshot and university-logo assets

## Important implementation notes

The default evaluation mode is local Ollama. The optional `ollama_groq_sequential` mode calls Ollama first and Groq second for answer evaluation; the Groq model default is `openai/gpt-oss-20b`. Groq does not generate questions or follow-ups. The optional comparison policy preserves provider outcomes, routes disagreement/uncertainty to review, and may retain one valid provider outcome when the other provider is unavailable. Browser camera video is local preview only; audio answers are submitted for processing.
