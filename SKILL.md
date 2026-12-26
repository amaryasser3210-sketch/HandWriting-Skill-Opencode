---
name: handwriting-doc
description: Create a PDF document rendered in the user's own handwriting font. Use when the user asks for a handwritten-style document, note, letter or solution sheet.
---

# Handwriting documents

1. Write the content to a UTF-8 text file. One source line is one line on the page (long lines wrap).
   - `# Title` makes an underlined heading.
   - `> result` draws a box around the line.
   - A blank line leaves a blank line.
   - Use plain text only: no Markdown bold, tables or LaTeX. Write maths as `Vf/Rf`, `√2`, `Ia²`.
2. Run the script that sits beside this file:

   python <this-skill-folder>/scripts/handwrite.py input.txt -o output.pdf

   Options: `--size 11`, `--seed 5` (repeatable layout), `--plain` (no ruled lines), `--font other.otf`.
3. If the script warns about missing characters, rewrite them in words and run it again.
4. Tell the user where the PDF is.

Needs: Python 3 with `reportlab` and `fonttools` (`pip install reportlab fonttools`).
Latin text only; Arabic is not supported.
