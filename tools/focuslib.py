"""Small helpers to edit the focus tree file as a list of focus blocks.

Used by the one-off splice scripts and by the branch generators.
"""
import re

FOCUS_FILE = 'usa_rework/common/national_focus/usa_rework_focus.txt'


def split_blocks(text):
    """Return (head, blocks, tail). blocks = list of (focus_id, block_text).

    Comments between blocks are kept attached to the following block.
    """
    starts = [m.start() for m in re.finditer(r'^\tfocus = \{', text, re.M)]
    if not starts:
        return text, [], ''
    head = text[:starts[0]]
    blocks = []
    pos = starts[0]
    for s in starts:
        depth = 0
        i = s
        while True:
            c = text[i]
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        end = i + 1
        if end < len(text) and text[end] == '\n':
            end += 1
        body = text[pos:end]
        fid = re.search(r'\bid = (\w+)', text[s:end]).group(1)
        blocks.append((fid, body))
        pos = end
    tail = text[pos:]
    return head, blocks, tail


def get_x(block):
    return int(re.search(r'^\t\tx = (-?\d+)', block, re.M).group(1))


def set_x(block, x):
    return re.sub(r'^(\t\tx = )-?\d+', lambda m: f'{m.group(1)}{x}', block, count=1, flags=re.M)


def strip_leading_comments(block):
    """Drop section-header comments that precede a focus block."""
    i = block.index('\tfocus = {')
    return block[i:]
