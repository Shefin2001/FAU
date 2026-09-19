"""Render 02_introduction_src.md to numbered-citation Markdown and Word.

Citations [@key; @key2] are renumbered in order of first appearance and the
reference list is emitted in that order. Inline and display LaTeX are turned
into Word runs with real sub- and superscripts, so no underscore or caret
reaches the page.
"""
import re
import sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = 'D:/FAU/Schaeffler/Shefin_extract/thesis/02_introduction_src.md'
OUT_MD = 'D:/FAU/Schaeffler/Shefin_extract/thesis/02_introduction.md'
OUT_DOCX = 'D:/FAU/Schaeffler/Shefin_extract/thesis/02_introduction.docx'

GREEK = {'eta': 'η', 'sigma': 'σ', 'theta': 'θ', 'alpha': 'α', 'nu': 'ν', 'lambda': 'λ',
         'rho': 'ρ', 'mu': 'µ', 'gamma': 'γ', 'Delta': 'Δ', 'pi': 'π'}
SYMBOLS = {'cdot': '·', 'approx': '≈', 'le': '≤', 'ge': '≥', 'times': '×', 'infty': '∞',
           'left': '', 'right': '', ',': '\u2009', 'qquad': '    ', 'quad': '  ', ' ': ' '}


# ---------------------------------------------------------------- citations
def renumber(text):
    body, refs = text.split('## References')
    order = []
    for grp in re.findall(r'\[(@[^\]]+)\]', body):
        for k in re.findall(r'@([\w]+)', grp):
            if k not in order:
                order.append(k)
    refmap = dict(re.findall(r'^\[@(\w+)\]: (.+)$', refs, flags=re.M))
    missing = [k for k in order if k not in refmap]
    unused = [k for k in refmap if k not in order]
    if missing or unused:
        sys.exit(f'citation mismatch: missing={missing} unused={unused}')
    num = {k: i + 1 for i, k in enumerate(order)}

    def rep(m):
        ns = sorted(num[k] for k in re.findall(r'@(\w+)', m.group(1)))
        return '[' + ','.join(str(n) for n in ns) + ']'

    body = re.sub(r'\[(@[^\]]+)\]', rep, body)
    reflines = [f'[{num[k]}] {refmap[k]}' for k in order]
    return body, reflines


# ---------------------------------------------------------------- latex -> runs
def latex_runs(s):
    """Return a list of (text, style) with style in {'n','i','sub','sup','isub','isup'}."""
    out = []

    def emit(txt, mode, italic_default):
        # latin letters in math are italic unless inside \mathrm / \text
        for ch in txt:
            ital = italic_default and ch.isalpha() and ch.isascii()
            if mode == 'n':
                out.append((ch, 'i' if ital else 'n'))
            else:
                out.append((ch, ('i' if ital else '') + mode))

    def parse(s, mode, italic):
        i = 0
        while i < len(s):
            c = s[i]
            if c == '\\':
                m = re.match(r'\\([A-Za-z]+|.)', s[i:])
                cmd = m.group(1)
                i += len(m.group(0))
                if cmd in ('mathrm', 'text', 'operatorname'):
                    arg, i = group(s, i)
                    parse(arg, mode, False)
                elif cmd in GREEK:
                    emit(GREEK[cmd], mode, False)
                elif cmd in SYMBOLS:
                    emit(SYMBOLS[cmd], mode, False)
                else:
                    emit(cmd, mode, False)
            elif c in '_^':
                i += 1
                if i < len(s) and s[i] == '{':
                    arg, i = group(s, i)
                else:
                    arg, i = s[i], i + 1
                parse(arg, 'sub' if c == '_' else 'sup', italic)
            elif c == '{':
                arg, i = group(s, i)
                parse(arg, mode, italic)
            elif c == '}':
                i += 1
            else:
                if c == '-' and mode == 'n':
                    c = '−'
                elif c == '-':
                    c = '−'
                emit(c, mode, italic)
                i += 1

    def group(s, i):
        while i < len(s) and s[i] == ' ':
            i += 1
        assert s[i] == '{', s
        depth, j = 0, i
        while True:
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                depth -= 1
                if depth == 0:
                    return s[i + 1:j], j + 1
            j += 1

    parse(s, 'n', True)
    # merge
    merged = []
    for ch, st in out:
        if merged and merged[-1][1] == st:
            merged[-1] = (merged[-1][0] + ch, st)
        else:
            merged.append((ch, st))
    return merged


def add_math(par, latex, size=None):
    for txt, st in latex_runs(latex):
        txt = re.sub(r' {2,}', ' ', txt) if '    ' not in txt else txt
        r = par.add_run(txt)
        r.italic = 'i' in st
        r.font.subscript = st.endswith('sub')
        r.font.superscript = st.endswith('sup')
        if size:
            r.font.size = size


def add_inline(par, text, bold=False, size=None):
    """Plain text with **bold** and $math$ segments."""
    for seg in re.split(r'(\$[^$]+\$|\*\*[^*]+\*\*)', text):
        if not seg:
            continue
        if seg.startswith('$'):
            add_math(par, seg[1:-1], size)
        elif seg.startswith('**'):
            add_inline(par, seg[2:-2], bold=True, size=size)
        else:
            r = par.add_run(seg)
            r.bold = bold
            if size:
                r.font.size = size


# ---------------------------------------------------------------- document
def build(body, reflines):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(sec, side, Cm(2.5))
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    st.font.size = Pt(11)
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(6)
    text_width = sec.page_width - sec.left_margin - sec.right_margin

    lines = body.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln:
            i += 1
            continue
        if ln.startswith('# '):
            doc.add_heading(ln[2:], level=1)
        elif ln.startswith('## '):
            doc.add_heading(ln[3:], level=2)
        elif ln.startswith('$$'):
            m = re.match(r'\$\$(.*?)\\qquad \((\d+)\)\$\$', ln)
            p = doc.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(text_width // 2, WD_TAB_ALIGNMENT.CENTER)
            p.paragraph_format.tab_stops.add_tab_stop(text_width, WD_TAB_ALIGNMENT.RIGHT)
            p.add_run('\t')
            add_math(p, m.group(1).strip())
            p.add_run(f'\t({m.group(2)})')
        elif ln.startswith('!['):
            m = re.match(r'!\[(.*)\]\((.*)\)', ln)
            doc.add_picture('D:/FAU/Schaeffler/Shefin_extract/thesis/' + m.group(2), width=Cm(14))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            head, rest = re.match(r'(Fig\. \d+\.) (.*)', m.group(1)).groups()
            r = cap.add_run(head + ' ')
            r.bold = True
            r.font.size = Pt(10.5)
            add_inline(cap, rest, size=Pt(10.5))
        elif ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(set(c) <= set('-: ') for c in cells):
                    rows.append(cells)
                i += 1
            ncol = len(rows[0])
            tbl = doc.add_table(rows=len(rows), cols=ncol)
            tbl.style = 'Table Grid'
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            # fixed layout, first column narrower
            weights = [0.16] + [0.84 / (ncol - 1)] * (ncol - 1)
            tblPr = tbl._tbl.tblPr
            layout = tblPr.makeelement(qn('w:tblLayout'), {qn('w:type'): 'fixed'})
            tblPr.append(layout)
            for r_i, row in enumerate(rows):
                for c_i, cell in enumerate(row):
                    tc = tbl.cell(r_i, c_i)
                    tc.width = int(text_width * weights[c_i])
                    p = tc.paragraphs[0]
                    p.paragraph_format.line_spacing = 1.0
                    p.paragraph_format.space_after = Pt(0)
                    add_inline(p, cell, bold=(r_i == 0), size=Pt(9))
            doc.add_paragraph()
            continue
        elif ln.startswith('**Table'):
            p = doc.add_paragraph()
            add_inline(p, ln, size=Pt(10.5))
        elif re.match(r'^\d+\. ', ln):
            p = doc.add_paragraph(style='List Number')
            add_inline(p, re.sub(r'^\d+\. ', '', ln))
        else:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, ln)
        i += 1

    doc.add_heading('References', level=2)
    for rl in reflines:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        r = p.add_run(rl)
        r.font.size = Pt(10)
    doc.save(OUT_DOCX)


if __name__ == '__main__':
    src = open(SRC, encoding='utf8').read()
    body, reflines = renumber(src)
    open(OUT_MD, 'w', encoding='utf8').write(body + '## References\n\n' + '\n\n'.join(reflines) + '\n')
    build(body, reflines)
    print('ok', len(reflines), 'references')
