"""The Markdown the notebooks use, turned into HTML. Standard library only.

It knows headings, paragraphs, lists, tables, quotes, code, rules, emphasis, links and $math$. Anything else,
raw HTML included, is shown as plain text, so nothing in a notebook can run a script on the site.
"""
import html
import re

FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})\s*([\w+#-]*)\s*$')
HEADING = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
RULE = re.compile(r'^ {0,3}([-*_])(?:\s*\1){2,}\s*$')
ITEM = re.compile(r'^( *)([-*+]|\d{1,9}[.)])( +)(?=\S)')
DIVIDER = re.compile(r'^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$')

SPAN = re.compile(r'''
    (?P<tick>`+)(?P<code>.+?)(?<!`)(?P=tick)(?!`)
  | \$\$(?P<block>[^$]+)\$\$
  | \$(?!\s)(?P<math>(?:\\.|\n(?!\n)|[^$\\\n])+?)(?<!\s)\$(?!\d)
  | \\(?P<escaped>[!-/:-@\[-`{-~])
  | (?P<image>!\[[^\]]*\]\([^)\s]*\))
  | \[(?P<text>[^\]\[]*)\]\((?P<to>https?://[^)\s]+)\)
  | (?P<url>https?://[^\s<>"]*[^\s<>".,;:!?)*])
''', re.X | re.S)
STRESS = [(re.compile(r'\*\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*\*\*', re.S), r'<em><strong>\1</strong></em>'),
          (re.compile(r'\*\*(?=\S)(.+?)(?<=\S)\*\*(?!\*)', re.S), r'<strong>\1</strong>'),
          (re.compile(r'(?<!\*)\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?!\*)', re.S), r'<em>\1</em>'),
          (re.compile(r'(?<!\w)_(?=[^\s_])(.+?)(?<=[^\s_])_(?!\w)', re.S), r'<em>\1</em>')]


def escape(text):
    return html.escape(html.unescape(text), quote=False)


def inline(text):
    """One line or paragraph. Finished pieces are parked behind private-use characters while the stress marks are read."""
    parked = []

    def park(piece):
        parked.append(piece)
        return f'\ue000{len(parked) - 1}\ue001'

    def span(m):
        if m['code'] is not None:
            code = m['code'].replace('\n', ' ')
            if code[0] == code[-1] == ' ' and code.strip():
                code = code[1:-1]
            return park(f'<code>{html.escape(code, quote=False)}</code>')
        if m['math'] or m['block']:
            return park(f'<span class="math">{html.escape(m["math"] or m["block"], quote=False)}</span>')
        if m['escaped']:
            return park(html.escape(m['escaped'], quote=False))
        if m['image']:
            return ''
        to = m['to'] or m['url']
        return park(f'<a href="{html.escape(to)}">{inline(m["text"]) if m["to"] else html.escape(to, quote=False)}</a>')

    text = escape(SPAN.sub(span, text))
    for pattern, tag in STRESS:
        text = pattern.sub(tag, text)
    text = re.sub(r' {2,}\n', '<br>', text)
    while '\ue000' in text:
        text = re.sub('\ue000(\\d+)\ue001', lambda m: parked[int(m[1])], text)
    return text


def starts_block(line):
    item = ITEM.match(line)
    return bool(FENCE.match(line) or HEADING.match(line) or RULE.match(line) or line.lstrip().startswith('>')
                or item and len(item[1]) < 4 and (not item[2][0].isdigit() or item[2][:-1] == '1'))


def cells(line):
    line = re.sub(r'(?<!\\)\|\s*$', '', re.sub(r'^\s*\|', '', line.strip()))
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]


def items(lines, at):
    """The list that starts at lines[at]: ([lines of each item], is it loose, where it ends)."""
    first = ITEM.match(lines[at])
    kind, out, loose, blank = first[2][-1], [], False, False
    while at < len(lines):
        line = lines[at]
        m = ITEM.match(line)
        depth = len(line) - len(line.lstrip())
        if out and line.strip() and depth >= width:   # belongs to the item above
            loose |= blank and not fenced
            fenced ^= bool(FENCE.match(line[width:]))
            out[-1].append(line[width:])
        elif not line.strip():
            if out:
                out[-1].append('')
        elif m and m[2][-1] == kind and not RULE.match(line):
            loose |= blank
            width, fenced = m.end(), False
            out.append([line[width:]])
        elif not blank and not starts_block(line):   # a paragraph may go on without its indent
            out[-1].append(line.lstrip())
        else:
            break
        blank = not line.strip()
        at += 1
    return out, loose, at


def blocks(text, tight=False):
    lines, out, at = text.split('\n'), [], 0
    while at < len(lines):
        line = lines[at]
        if not line.strip():
            at += 1
            continue
        fence, heading = FENCE.match(line), HEADING.match(line)
        if fence:
            end = at + 1
            while end < len(lines) and not re.match(rf'^ {{0,3}}{re.escape(fence[1])}\s*$', lines[end]):
                end += 1
            kind = f' class="language-{html.escape(fence[2])}"' if fence[2] else ''
            out.append(f'<pre tabindex="0"><code{kind}>{html.escape(chr(10).join(lines[at + 1:end]), quote=False)}\n</code></pre>')
            at = end + 1
        elif heading:
            level = len(heading[1])
            out.append(f'<h{level}>{inline(heading[2])}</h{level}>')
            at += 1
        elif RULE.match(line):
            out.append('<hr>')
            at += 1
        elif line.lstrip().startswith('>'):
            quoted = []
            while at < len(lines) and lines[at].strip() and (lines[at].lstrip().startswith('>') or not starts_block(lines[at])):
                quoted.append(re.sub(r'^\s*> ?', '', lines[at]))
                at += 1
            out.append(f'<blockquote>{blocks(chr(10).join(quoted))}</blockquote>')
        elif ITEM.match(line):
            found, loose, end = items(lines, at)
            start = ITEM.match(line)[2]
            tag = 'ol' if start[0].isdigit() else 'ul'
            begin = f' start="{int(start[:-1])}"' if tag == 'ol' and int(start[:-1]) != 1 else ''
            out.append(f'<{tag}{begin}>' + ''.join(f'<li>{blocks(chr(10).join(i), not loose)}</li>' for i in found) + f'</{tag}>')
            at = end
        elif '|' in line and at + 1 < len(lines) and DIVIDER.match(lines[at + 1]) and len(cells(line)) == len(cells(lines[at + 1])):
            head = cells(line)
            rows, at = [], at + 2
            while at < len(lines) and lines[at].strip() and not starts_block(lines[at]):
                rows.append((cells(lines[at]) + [''] * len(head))[:len(head)])
                at += 1
            out.append('<table tabindex="0"><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in row) + '</tr>' for row in rows) + '</tbody></table>')
        else:
            words = [line]
            at += 1
            under = None
            while at < len(lines) and lines[at].strip():
                under = re.match(r'^ {0,3}(=+|-+)\s*$', lines[at])
                if under or starts_block(lines[at]):
                    break
                words.append(lines[at].lstrip())
                at += 1
            body = inline('\n'.join(words).strip())
            if under:   # a line of dashes right under text makes it a heading
                out.append(f'<h{1 if under[1][0] == "=" else 2}>{body}</h{1 if under[1][0] == "=" else 2}>')
                at += 1
            elif body:
                out.append(body if tight else f'<p>{body}</p>')
    return '\n'.join(out)
