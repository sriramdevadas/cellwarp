#!/usr/bin/env python3
"""brief12_numbers_census.py: the numbers of the texts, read against the stored values.

Revision brief 12 (paper PONE-D-26-42571). The rules are the block "Brief 12 (issued
2026-12-14)" of analysis/redteam/revision/PLAN.md, committed before this script existed.

What the script does
  1. It lists every number written in digits in the four files of the paper (the manuscript
     outside its reference list, S1 Text, S2 Text, the declarations), each with its file,
     line, sentence and place in the sentence. A sign, a decimal part, separators of
     thousands, a percent sign and a power of ten belong to the number; each end of a range
     is a number of its own. A name that holds digits (a gene symbol, an accession, a file
     name, a DOI) is listed once, as an identifier, and is not taken apart.
  2. It gives each number a kind by pattern (citation, label, date/version/identifier,
     parameter, result), says whether its sentence is new or changed against the paper as
     submitted (the files at commit 4b2d14b, citations in square brackets left out of the
     comparison), whether the sentence states a bound or an extreme, and which of the rules
     (i) to (iv) of the block asks for a source.
  3. It reads brief12_numbers_sources.csv, the table of the decisions that no pattern makes
     (a kind, whether a sentence states a bound or an extreme) and of the sources: for each
     number the tracked file and the field, the point of the reading rule, a formula where
     point 7 applies, a note.
  4. It reads every stored value from the file at the tip, applies the reading rule and
     writes the outcome: brief12_numbers_census.csv (one row for each number) and
     brief12_numbers_census.json (the counts).

Nothing is decided here by the line number of one case: the script holds patterns, and
every decision on a single number stands in the table of sources.

A run without an option writes the two files. The options:
  --check                      makes the census again and compares it with the two files as
                               they stand; it says so if a control has another outcome than
                               the block fixes.
  --worklist FILE[:FROM[-TO]]  prints the numbers of some lines with kind, flags and outcome
                               (a working view; with --open only the sentences that hold a
                               number without an outcome).
  --loose                      a working run: faults of the table of sources are listed and
                               nothing is written.

It computes nothing from data: it reads stored values and applies arithmetic to them only
where the table of sources gives a formula (point 7 of the reading rule). A source whose
name begins with "bg:" is a tracked file of the basal-ganglia repository, which ground rule
4 of the brief allows to be read where a text quotes a value that only it holds; the script
reads that repository and writes nothing into it (its one git call there lists the tracked
files, with optional locks off), and the tables show such a source under
~/cellwarp_plans/cellwarp-basal-ganglia/.
"""
import argparse
import csv
import io
import json
import math
import re
import subprocess
import sys
from collections import Counter, OrderedDict, defaultdict
from decimal import Decimal, ROUND_HALF_UP, getcontext, localcontext
from pathlib import Path

getcontext().prec = 60

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SUBMITTED = '4b2d14b'
TEXTS = OrderedDict([
    ('MS', 'docs/submission/plosone/manuscript_combined.txt'),
    ('S1', 'docs/submission/plosone/S1_Text.txt'),
    ('S2', 'docs/submission/plosone/S2_Text.txt'),
    ('DECL', 'docs/declarations.txt'),
])
SOURCES = HERE / 'brief12_numbers_sources.csv'
OUT_CSV = HERE / 'brief12_numbers_census.csv'
OUT_JSON = HERE / 'brief12_numbers_census.json'

KINDS = ('citation', 'label', 'date, version or identifier', 'parameter', 'result')
OUTCOMES = ('agrees', 'agrees (tie)', 'does not agree', 'approximate, not the rounding',
            'no source found', 'unchanged since submission, not read again', 'not read')


class CensusError(Exception):
    pass


# --------------------------------------------------------------------------------------
# 1. The text: lines in scope, blocks, sentences
# --------------------------------------------------------------------------------------

def read_tip(path):
    return (ROOT / path).read_text(encoding='utf-8')


def read_submitted(path):
    """The file as the paper as submitted had it, or None if the commit does not hold it."""
    r = subprocess.run(['git', 'show', '%s:%s' % (SUBMITTED, path)], cwd=str(ROOT),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        return None
    return r.stdout.decode('utf-8')


def banner_line(lines, name):
    """Line number (1-based) of a banner: the name alone between two lines of '='."""
    hits = [i + 1 for i, l in enumerate(lines)
            if l.strip() == name and 0 < i < len(lines) - 1
            and set(lines[i - 1].strip()) == {'='} and set(lines[i + 1].strip()) == {'='}]
    if len(hits) != 1:
        raise CensusError('banner %r found %d times' % (name, len(hits)))
    return hits[0]


def scope_of(key, lines):
    """Set of line numbers that are read. For the manuscript the reference list is left
    out: the lines between the banner References and the banner Supporting information."""
    keep = set(range(1, len(lines) + 1))
    info = {}
    if key == 'MS':
        a = banner_line(lines, 'References')
        b = banner_line(lines, 'Supporting information')
        info = {'banner_references': a, 'banner_supporting_information': b}
        for i in range(a + 1, b):
            keep.discard(i)
    return keep, info


def blocks_of(key, lines, keep):
    """Blocks of text that are split into sentences. In the three texts of the paper every
    non-empty line is a block (a paragraph, a heading, a row of Table 1). The declarations
    are wrapped by hand: there a block is a run of non-empty lines, and a new block also
    begins at a line that opens a list item ('- ') and at a line of '='.
    A block is (text, charmap, in_table); charmap[i] is (line, column) of character i."""
    out = []
    in_table = False
    if key != 'DECL':
        for i, l in enumerate(lines, 1):
            if l.strip() == '#TABLE-BEGIN':
                in_table = True
                continue
            if l.strip() == '#TABLE-END':
                in_table = False
                continue
            if i not in keep or not l.strip():
                continue
            out.append((l, [(i, c + 1) for c in range(len(l))], in_table))
        return out
    cur = []

    def flush():
        if not cur:
            return
        text, cmap = '', []
        for n, (i, l) in enumerate(cur):
            s = l.strip()
            off = len(l) - len(l.lstrip())
            if n:
                text += ' '
                cmap.append((i, 0))
            text += s
            cmap.extend((i, off + c + 1) for c in range(len(s)))
        out.append((text, cmap, False))
        del cur[:]

    for i, l in enumerate(lines, 1):
        s = l.strip()
        if i not in keep or not s:
            flush()
            continue
        if set(s) == {'='}:
            flush()
            cur.append((i, l))
            flush()
            continue
        if s.startswith('- '):
            flush()
        cur.append((i, l))
    flush()
    return out


ABBREVIATIONS = ('Fig.', 'Figs.', 'e.g.', 'i.e.', 'vs.', 'al.', 'cf.', 'approx.', 'ed.', 'eds.')
SENT_END = re.compile(r'[.!?][)"\'\]\u201d\u2019]*\s+')


def split_sentences(text, in_table=False):
    """Spans (start, end) of the sentences of a block. A sentence ends at '.', '!' or '?'
    followed by blank space and then a capital letter, a digit, an opening bracket or a
    sign; not after an abbreviation, and not after the number that opens a numbered heading."""
    if in_table:
        return [(0, len(text))]
    spans, start = [], 0
    for m in SENT_END.finditer(text):
        end = m.end()
        nxt = text[end:end + 1]
        if not nxt:
            break
        if not (nxt.isupper() or nxt.isdigit() or nxt in '([\u201c"\'\u2018\u2212+~\u2248'):
            continue
        before = text[start:m.start() + 1]
        words = before.split()
        if words and any(words[-1].endswith(a) for a in ABBREVIATIONS):
            continue
        if re.fullmatch(r'\d+\.', before.strip()):
            continue
        spans.append((start, end))
        start = end
    if start < len(text):
        spans.append((start, len(text)))
    return spans


CITATION = re.compile(r'\[\d+(?:\s*[,\u2013-]\s*\d+)*\]')


def normal_form(sentence):
    """The form in which sentences are compared with the paper as submitted: citations in
    square brackets left out, runs of blank space taken as one."""
    return ' '.join(CITATION.sub('', sentence).split())


def sentences_of(key, text, scoped=True):
    """Sentences of a file. The file as submitted is read whole (scoped=False): it only
    serves the comparison, and its banners are not those of the tip."""
    lines = text.split('\n')
    if scoped:
        keep, info = scope_of(key, lines)
    else:
        keep, info = set(range(1, len(lines) + 1)), {}
    out = []
    for btext, cmap, in_table in blocks_of(key, lines, keep):
        for a, b in split_sentences(btext, in_table):
            s = btext[a:b]
            if s.strip():
                out.append({'text': s, 'cmap': cmap[a:b], 'in_table': in_table,
                            'line': cmap[a][0], 'block_start': a == 0})
    return out, info


# --------------------------------------------------------------------------------------
# 2. The numbers: a scan of each sentence
# --------------------------------------------------------------------------------------

SUP = '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079'
SUPSIGN = '\u207a\u207b'
SUPMAP = dict((c, str(i)) for i, c in enumerate(SUP))
SUPMAP.update({'\u207b': '-', '\u207a': '+'})
MINUS = '\u2212'
MONTHS = ('January|February|March|April|May|June|July|August|September|October|November|'
          'December')
EXTENSIONS = 'json|csv|py|md|txt|h5ad|npy|yml|yaml|toml|xlsx|tsv|sh|log'
LOCAL_DIRS = ('analysis', 'output', 'scripts', 'data', 'reproduce', 'src', 'tests', 'docs',
              'figures')

NUMBER = re.compile(r'''
    (?<![A-Za-z0-9_])
    (?P<sign>(?<![)\]%(sup)s%(supsign)s])[+%(minus)s-](?=\d))?
    (?P<int>\d{1,3}(?:,\d{3})+(?!\d)|\d+)
    (?P<frac>\.\d+)?
    (?:
        (?P<exp>[eE](?P<expsign>[+%(minus)s-]?)(?P<expdig>\d+))(?![A-Za-z0-9])
      | (?P<pow>\s?\u00d7\s?10(?P<powsup>[%(supsign)s]?[%(sup)s]+))
      | (?P<barepow>[%(supsign)s]?[%(sup)s]+)
      | (?P<mult>M)(?![A-Za-z0-9])
      | (?P<suf>st|nd|rd|th|x|n)(?![A-Za-z0-9])
    )?
    (?P<pct>%%)?
''' % {'sup': SUP, 'supsign': SUPSIGN, 'minus': MINUS}, re.X)


def _is_path(m, text):
    s = m.group(0)
    first = s.split('/')[0]
    if first not in LOCAL_DIRS:
        return False
    return s.endswith('/') or s.count('/') >= 2 or re.search(r'\.(?:%s)\b' % EXTENSIONS, s)


def _number_ok(m, text):
    # a number that runs straight into a letter is part of a name (40S, 2A): not a number
    nxt = text[m.end():m.end() + 1]
    if nxt and nxt.isascii() and nxt.isalpha():
        return False
    if m.group('barepow') and not (m.group('int') == '10' and not m.group('frac')):
        return False
    return True


SCAN = [
    ('url', re.compile(r'https?://\S+'), None),
    ('doi', re.compile(r'(?:doi:)?10\.\d{4,9}/[^\s;,)]+'), None),
    ('path', re.compile(r'(?<![\w/.\-])(?:[A-Za-z_][\w.\-]*/)+[\w.\-*]*(?:::\w+)?'), _is_path),
    ('file name', re.compile(r'(?<![\w/.\-])[\w\-*]+(?:\.[\w\-*]+)*\.(?:%s)(?![A-Za-z0-9])'
                             % EXTENSIONS), None),
    ('name with underscores', re.compile(r'(?<![\w.])[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+'), None),
    ('date', re.compile(r'(?<![\d\-])\d{4}-\d{2}-\d{2}(?![\d\-])'), None),
    ('date', re.compile(r'(?<![\d.,])\d{1,2} (?:%s) \d{4}(?!\d)' % MONTHS), None),
    ('date as version', re.compile(r'(?<![\w.,])20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])'
                                   r'(?![\w]|[.,]\d)'), None),
    ('version', re.compile(r'(?<![A-Za-z0-9])v\d+(?:\.\d+)*'), None),
    ('version', re.compile(r'(?<![\w.])\d+\.\d+\.\d+(?![\w]|\.\d)'), None),
    ('genome build', re.compile(r'(?<![A-Za-z0-9])GRC[hm]\d+(?:\.p\d+)?'), None),
    ('name with hyphens', re.compile(r'(?<![\w\-])(?!top-)[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*'
                                     r'-[A-Za-z0-9]*\d[A-Za-z0-9]*(?:-[A-Za-z0-9]+)*'), None),
    ('10x', re.compile(r'(?<![\w.,])10x(?![A-Za-z0-9])'), None),
    ('figure panel', re.compile(r'(?<=Fig )\d+[A-F](?:,[A-F]|/\d*[A-F]|\u2013\d*[A-F])*'
                                r'(?![A-Za-z0-9])'), None),
    ('chemistry', re.compile(r'(?<![\w.,])\d[\u2032\'](?= v\d)'), None),
    ('alignment name', re.compile(r'(?<![\w.,])\d+-way\b'), None),
    ('ontology identifier', re.compile(r'\b[A-Z]{2,10}:\d{4,}\b'), None),
    ('one to one', re.compile(r'(?<![\w.:])1:1(?![\w.:])'), None),
    ('number', NUMBER, _number_ok),
    ('name with digits', re.compile(r'(?<![A-Za-z0-9])(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])'
                                    r'[A-Za-z0-9]+'), None),
    ('superscript', re.compile(r'[%s]+' % SUP), None),
]
TRAILING = '.,;:)]\'"'


def scan(text):
    """Tokens of a sentence that hold a digit: (start, end, class, match)."""
    out, i, n = [], 0, len(text)
    while i < n:
        hit = None
        for name, rx, ok in SCAN:
            m = rx.match(text, i)
            if m and m.end() > i and (ok is None or ok(m, text)):
                hit = (name, m)
                break
        if not hit:
            i += 1
            continue
        name, m = hit
        end = m.end()
        if name in ('url', 'doi', 'path', 'file name'):
            while end > i + 1 and text[end - 1] in TRAILING:
                end -= 1
        tok = text[i:end]
        if any(ch.isnumeric() for ch in tok):
            out.append((i, end, name, m))
        i = end
    return out


def parse_number(m):
    """Value and printed precision of a number token."""
    sign = -1 if m.group('sign') in (MINUS, '-') else 1
    digits = m.group('int').replace(',', '')
    frac = m.group('frac') or ''
    mant = Decimal(digits + frac)
    d = len(frac) - 1 if frac else 0
    info = {'decimals': d, 'sig': None, 'power': False, 'percent': bool(m.group('pct')),
            'suffix': m.group('suf') or '', 'signed': bool(m.group('sign')),
            'separators': ',' in m.group('int'), 'integer': not frac}
    value = mant
    if m.group('exp'):
        e = int((m.group('expsign') or '').replace(MINUS, '-') + m.group('expdig'))
        value = mant.scaleb(e)
        info['power'] = True
    elif m.group('pow'):
        e = int(''.join(SUPMAP[c] for c in m.group('powsup')))
        value = mant.scaleb(e)
        info['power'] = True
    elif m.group('barepow'):
        e = int(''.join(SUPMAP[c] for c in m.group('barepow')))
        value = Decimal(1).scaleb(e)
        mant = Decimal(1)
        info['power'] = True
        info['bare_power'] = True
    elif m.group('mult'):
        value = mant * 1000000
        info['multiplier'] = 'M'
    if info['power']:
        info['sig'] = len(mant.as_tuple().digits) if not info.get('bare_power') else 1
    info['value'] = value * sign
    return info


# --------------------------------------------------------------------------------------
# 3. Kinds by pattern
# --------------------------------------------------------------------------------------

LABEL_WORD = (r'(?:Figs?|Figure|Table|Text|Sheet|Sections?|SECTION|sections?|Layer|Level|'
              r'item|panel|half|nulls|\u00a7)')
LABEL_BEFORE = re.compile(LABEL_WORD + r'\s?$')
LABEL_LIST_BEFORE = re.compile(LABEL_WORD + r'\s?\d+(?:\s?(?:,|and|to|\u2013|-)\s?\d+)*'
                               r'\s?(?:,|and|to|\u2013|-)\s?$')
S_LABEL = re.compile(r'S\d+$')
S_LABEL_AFTER = re.compile(r'(?:\u2013S\d+)?\s(?:Fig|Table|Text)\b')
T_LABEL = re.compile(r'T\d{1,3}$')
YEAR = re.compile(r'(?:19|20)\d\d$')
CITE_BEFORE = re.compile(r'et al\.?,?\s\(?$')
PACKAGE_BEFORE = re.compile(r'(?:Python|numpy|scipy|scikit-learn|statsmodels|scanpy|anndata|'
                            r'pandas|release|Release|version|Version)\s$')
MONTH_BEFORE = re.compile(r'(?:%s)\s$' % MONTHS)

PARAM_AFTER = re.compile(
    r'(?:[- ](?:label[- ])?(?:permutations?|iterations?|replicates?|resamples|draws?|bins?|'
    r'partitions|random|matched draws|donor splits|splits|self-comparisons|times\s(?:each|in)\b|'
    r'equal-frequency|latent factors|factor\b)'
    r'|-(?:permutation|iteration|draw|point|by-|cell (?:inclusion )?threshold|cell cap|'
    r'cell subsampling cap|cell inclusion)'
    r'|% (?:CI\b|CIs\b|confidence|interval|intervals|cumulative|variance|threshold|'
    r'cell subsampling|of cells per type)'
    r'|(?:st|nd|rd|th) percentiles?)')
PARAM_BEFORE = re.compile(
    r'(?:\bseed(?: of| =|:)?\s|\bk\s?(?:=|\u2208|\u2265)\s?\{?|\bK\s?=\s?|\u03b1\s?=\s?|\btop[- ]|'
    r'\bsignal\s(?:=\s)?|\bFisher\s|\bbootstrap\s|\bnominal\s|\bthreshold of\s)$')
K_LIST_BEFORE = re.compile(r'\bk\s?(?:=|\u2208)\s?\{?\d+(?:,\s?\d+)*(?:,|\sand|,\sand)\s?$')


def kind_of(tok_class, tok, m, left, right, sent):
    """(kind, the pattern that gave it). left and right are the text of the sentence before
    and after the token."""
    if tok_class in ('url', 'doi', 'path', 'file name', 'name with underscores',
                     'genome build', '10x', 'chemistry', 'alignment name',
                     'ontology identifier'):
        return 'date, version or identifier', tok_class
    if tok_class in ('date', 'date as version', 'version'):
        return 'date, version or identifier', tok_class
    if tok_class == 'one to one':
        return 'label', '1:1, the name of the orthology relation (one to one)'
    if tok_class == 'figure panel':
        return 'label', 'panel of a figure'
    if tok_class == 'name with hyphens':
        if re.match(r'(?:Layer|[Rr]ank)-\d+$', tok):
            return 'label', 'Layer-n, rank-n'
        return 'date, version or identifier', tok_class
    if tok_class == 'name with digits':
        if S_LABEL.match(tok) and S_LABEL_AFTER.match(right):
            return 'label', 'S-number of a figure, table or text'
        if T_LABEL.match(tok):
            return 'label', 'row of S13 Table'
        return 'date, version or identifier', tok_class
    if tok_class == 'superscript':
        return 'label', 'superscript mark'
    # a number
    lb = left.rfind('[')
    if lb >= 0 and ']' not in left[lb:]:
        rb = right.find(']')
        if rb >= 0 and re.fullmatch(r'\d+(?:\s*[,\u2013-]\s*\d+)*', left[lb + 1:] + tok + right[:rb]):
            return 'citation', 'in square brackets'
    if YEAR.match(tok):
        if CITE_BEFORE.search(left):
            return 'citation', 'year after et al.'
        if left.endswith('Sun '):
            return 'date, version or identifier', 'name of an atlas'
        if MONTH_BEFORE.search(left):
            return 'date, version or identifier', 'year after a month'
    if LABEL_BEFORE.search(left) or LABEL_LIST_BEFORE.search(left):
        return 'label', 'after the word for a figure, table, section, layer, level, item or sheet'
    if left.endswith('(') and right.startswith(')') and re.fullmatch(r'\d{1,2}', tok) \
            and re.match(r'\)\s[A-Za-z"\u201c]', right) and not re.search(r'[A-Za-z0-9]$', left[:-1]):
        return 'label', 'number of a list item in brackets'
    if not left.strip() and re.match(r'\.\s\S', right) and re.fullmatch(r'\d{1,2}', tok):
        return 'label', 'number of a heading'
    if left.endswith('rank ') and right.startswith(' ='):
        return 'label', 'rank n ='
    if PACKAGE_BEFORE.search(left):
        return 'date, version or identifier', 'after the name of a package or the word release or version'
    if left.endswith('>=') and re.match(r'\sfloor', right):
        return 'date, version or identifier', 'version floor'
    if PARAM_BEFORE.search(left) or (K_LIST_BEFORE.search(left) and not right.startswith(' of ')):
        return 'parameter', 'after seed, k =, K =, alpha =, signal, Fisher, bootstrap'
    if PARAM_AFTER.match(right) or (tok.endswith('%') and PARAM_AFTER.match('%' + right)) \
            or (re.search(r'\d(?:st|nd|rd|th)$', tok) and re.match(r'\spercentiles?\b', right)):
        return 'parameter', 'before permutations, iterations, replicates, draws, bins, splits, a threshold or a confidence level'
    if tok in ('1:1',):
        return 'parameter', '1:1'
    return 'result', 'default'


# --------------------------------------------------------------------------------------
# 4. Bound or extreme, by pattern
# --------------------------------------------------------------------------------------

NUMTOK = r'[+%s]?\d' % MINUS
BOUND_PATTERNS = [
    ('a bound word before a number', re.compile(
        r'(?:\bat most|\bat least|\bno more than|\bnot more than|\bno fewer than|\bup to|'
        r'\bbelow|\babove|\bunder|\bover|\bwithin|\bexceed(?:s|ed|ing)?|\bless than|'
        r'\bmore than|\bfewer than|\bgreater than|\bat or below|\bat or above|\bpast|'
        r'\b(?:larger|smaller|higher|lower|longer|shorter|wider|narrower|stronger|weaker) than|'
        r'[<>\u2264\u2265])\s?(?:about |roughly |nearly |a |an |the |its |~|\u2248\s?)?'
        r'(?:[A-Za-z\u03c1|]{1,12}\s(?:of\s)?)?' + NUMTOK)),
    ('a bound word after a number', re.compile(
        r'\d%?(?:\s[a-z]+){0,2}\s(?:or less|or more|or fewer|at most|at least)\b')),
    ('an extreme', re.compile(
        r'\b(?:largest|smallest|highest|lowest|maximum|minimum|strongest|weakest|peaks?|'
        r'best|hardest|extremes?|ceilings?|floor|never|most divergent|at the bottom|'
        r'no greater than|no better than)\b', re.I)),
    ('a range of numbers', re.compile(
        (r'(?:\d%?\s?\u2013\s?[+@]?\d|\d%?\sto\s[+@]?\d|\bbetween\s[+@]?\d[\d.,]*%?\sand\s'
         r'[+@]?\d|\bfrom\s[+@]?\d[\d.,]*%?\s(?:[a-z]+\s){0,3}to\s)').replace('@', MINUS))),
]


def bound_by_pattern(sent):
    hits = [name for name, rx in BOUND_PATTERNS if rx.search(sent)]
    return hits


# --------------------------------------------------------------------------------------
# 5. The table of sources
# --------------------------------------------------------------------------------------

SOURCE_COLUMNS = ['file', 'line', 'printed', 'occurrence', 'kind', 'sentence_states_bound',
                  'source_file', 'source_field', 'rule', 'formula', 'note']
RULE_CODES = ('1', '2<', '2<=', '2>', '2>=', '3min', '3max', '4', '5f', '5p', '6', '7', '8', '8s', 'each')
BG_PREFIX = 'bg:'
BG_ROOT = Path.home() / 'cellwarp_plans' / 'cellwarp-basal-ganglia'
BG_SHOWN = '~/cellwarp_plans/cellwarp-basal-ganglia/'


def load_sources():
    """The table of sources, keyed by (file, line, printed, occurrence in the line)."""
    out = OrderedDict()
    if not SOURCES.exists():
        return out
    with open(SOURCES, encoding='utf-8', newline='') as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != SOURCE_COLUMNS:
            raise CensusError('columns of the table of sources: %r' % (rd.fieldnames,))
        for n, r in enumerate(rd, 2):
            key = (r['file'], int(r['line']), r['printed'], int(r['occurrence'] or 1))
            if key in out:
                raise CensusError('table of sources, row %d: a second row for %r' % (n, key))
            if r['kind'] and r['kind'] not in KINDS:
                raise CensusError('table of sources, row %d: kind %r' % (n, r['kind']))
            if r['sentence_states_bound'] not in ('', 'yes', 'no'):
                raise CensusError('table of sources, row %d: sentence_states_bound %r' % (n, r['sentence_states_bound']))
            codes = [c.strip() for c in r['rule'].split(',') if c.strip()]
            for c in codes:
                if c not in RULE_CODES:
                    raise CensusError('table of sources, row %d: rule %r' % (n, c))
            r['_codes'] = codes
            r['_row'] = n
            out[key] = r
    return out


# --------------------------------------------------------------------------------------
# 6. Stored values: files and fields
# --------------------------------------------------------------------------------------

NUMERIC_TEXT = re.compile(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$')


def to_number(v):
    """Numbers are kept as exact decimals of the text that the file holds."""
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, Decimal):
        return v
    if isinstance(v, int):
        return Decimal(v)
    if isinstance(v, float):
        return Decimal(repr(v))
    if isinstance(v, str):
        s = v.strip()
        if NUMERIC_TEXT.match(s):
            return Decimal(s)
        return v
    return v


def _json_constant(s):
    return Decimal(s.replace('Infinity', 'Infinity'))


class Store(object):
    """Reads tracked files once and follows a field into them."""

    def __init__(self):
        self.cache = {}
        r = subprocess.run(['git', 'ls-files'], cwd=str(ROOT), stdout=subprocess.PIPE, check=True)
        self.tracked = set(r.stdout.decode('utf-8').split('\n'))
        r = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=str(ROOT),
                           stdout=subprocess.PIPE, check=True)
        self.modified = set(l[3:] for l in r.stdout.decode('utf-8').split('\n') if l.strip())
        self.bg_tracked = None
        self.used = OrderedDict()

    def path_of(self, name):
        if name.startswith(BG_PREFIX):
            rel = name[len(BG_PREFIX):]
            if self.bg_tracked is None:
                r = subprocess.run(['git', '--no-optional-locks', '-C', str(BG_ROOT), 'ls-files'],
                                   stdout=subprocess.PIPE, check=True)
                self.bg_tracked = set(r.stdout.decode('utf-8').split('\n'))
            if rel not in self.bg_tracked:
                raise CensusError('not a tracked file of the basal-ganglia repository: %s' % rel)
            return BG_ROOT / rel
        if name not in self.tracked:
            raise CensusError('not a tracked file: %s' % name)
        if name in self.modified:
            raise CensusError('the tracked file differs from the tip: %s' % name)
        return ROOT / name

    def load(self, name):
        if name in self.cache:
            return self.cache[name]
        p = self.path_of(name)
        suffix = p.suffix.lower()
        if suffix == '.json':
            with open(p, encoding='utf-8') as fh:
                data = json.load(fh, parse_float=Decimal, parse_int=Decimal, parse_constant=_json_constant)
        elif suffix in ('.csv', '.tsv'):
            with open(p, encoding='utf-8-sig', newline='') as fh:
                rd = csv.reader(fh, delimiter='\t' if suffix == '.tsv' else ',')
                table = [row for row in rd]
            head = [(h if h.strip() else 'col%d' % i) for i, h in enumerate(table[0])] if table else []
            rows = [OrderedDict((h, (row[i] if i < len(row) else '')) for i, h in enumerate(head))
                    for row in table[1:]]
            data = {'rows': rows, 'nrows': Decimal(len(rows)), 'ncols': Decimal(len(head)),
                    'columns': head, 'table': table}
        elif suffix == '.xlsx':
            import openpyxl
            wb = openpyxl.load_workbook(str(p), data_only=True, read_only=True)
            sheets = OrderedDict()
            for ws in wb.worksheets:
                table = [list(row) for row in ws.iter_rows(values_only=True)]
                sheets[ws.title] = _sheet(table)
            data = {'sheets': sheets, 'sheet_names': list(sheets)}
        else:
            data = {'text': p.read_text(encoding='utf-8')}
        self.cache[name] = data
        return data

    def get(self, name, field):
        self.used[name] = self.used.get(name, 0) + 1
        if field == 'header_ncols':
            with open(self.path_of(name), encoding='utf-8-sig', newline='') as fh:
                return Decimal(len(next(csv.reader(fh))))
        data = self.load(name)
        if field.startswith('re{'):
            return _regex_field(data['text'], field, name)
        return _strip(follow(data, split_field(field), name, field))


def _sheet(table):
    """A sheet as rows under its header row. The header is the first row; a field can name
    another one with header=N (see follow)."""
    return {'table': table, 'nrows_all': Decimal(len(table))}


def _rows_under(table, header_row):
    head = [('' if h is None else str(h)) for h in table[header_row - 1]]
    rows = []
    for row in table[header_row:]:
        if all(c is None or str(c).strip() == '' for c in row):
            continue
        rows.append(OrderedDict((h, row[i] if i < len(row) else None) for i, h in enumerate(head)))
    return rows


def _regex_field(text, field, name):
    m = re.fullmatch(r're\{(.*)\}(?:#(\*|\d+))?', field, flags=re.S)
    if not m:
        raise CensusError('field %r of %s' % (field, name))
    hits = [h.group(1) if h.groups() else h.group(0) for h in re.finditer(m.group(1), text, flags=re.M)]
    # a Python literal may separate its digits with underscores (10_000)
    hits = [re.sub(r'(?<=\d)_(?=\d)', '', h) for h in hits]
    pick = m.group(2)
    if pick == '*':
        return [to_number(h) for h in hits]
    if pick:
        return to_number(hits[int(pick) - 1])
    if len(hits) != 1:
        raise CensusError('field %r of %s matches %d times' % (field, name, len(hits)))
    return to_number(hits[0])


def split_field(field):
    parts, cur, depth = [], '', 0
    for ch in field:
        if ch in '{[':
            depth += 1
        elif ch in '}]':
            depth -= 1
        if ch == '.' and depth == 0:
            parts.append(cur)
            cur = ''
        else:
            cur += ch
    parts.append(cur)
    return parts


PART = re.compile(r'(?P<name>\{[^}]*\}|[^\[\]{}]*)(?P<sel>(?:\[[^\]]*\])*)$')
CONDITION = re.compile(r'(?P<key>[^=!<>~]+?)\s*(?P<op>!=|<=|>=|=|<|>|~)\s*(?P<val>.*)$')


class Many(list):
    """Several values that a field yields at once (a '*' in the field)."""


def _strip(v):
    if isinstance(v, Many):
        return [_strip(e) for e in v]
    if isinstance(v, list):
        return [_strip(e) for e in v]
    if isinstance(v, dict):
        return v
    return to_number(v)


def _match(elem, cond, where):
    m = CONDITION.match(cond)
    if not m:
        raise CensusError('condition %r in %s' % (cond, where))
    key, op, val = m.group('key').strip(), m.group('op'), m.group('val').strip()
    if isinstance(elem, dict):
        if key not in elem:
            return False
        got = elem[key]
    else:
        return False
    a, b = to_number(got), to_number(val)
    if op == '~':
        return re.search(val, '' if got is None else str(got)) is not None
    if isinstance(a, Decimal) and isinstance(b, Decimal):
        return {'=': a == b, '!=': a != b, '<': a < b, '<=': a <= b, '>': a > b, '>=': a >= b}[op]
    sa, sb = ('' if got is None else str(got).strip()), val
    if op == '=':
        return sa == sb
    if op == '!=':
        return sa != sb
    raise CensusError('condition %r compares text in %s' % (cond, where))


def _step_name(obj, name, where):
    if name == '':
        return obj
    if name.startswith('{'):
        name = name[1:-1]
    if isinstance(obj, dict):
        m = re.fullmatch(r'header=(\d+)', name)
        if m and 'table' in obj:
            return {'rows': _rows_under(obj['table'], int(m.group(1)))}
        if name == 'rows' and 'table' in obj and 'rows' not in obj:
            return _rows_under(obj['table'], 1)
        if name not in obj:
            raise CensusError('no key %r in %s (keys: %s)' % (name, where, ', '.join(list(map(str, obj))[:12])))
        return obj[name]
    if isinstance(obj, list):
        if re.fullmatch(r'-?\d+', name):
            return obj[int(name)]
        raise CensusError('a list where the key %r is asked, in %s' % (name, where))
    raise CensusError('nothing under %r in %s' % (name, where))


def _step_selector(obj, sel, where):
    """sel without its brackets: '*', '*cond&cond' (all that match), 'n' (index), 'cond&cond'
    (the one that matches)."""
    items = list(obj.values()) if isinstance(obj, dict) else obj
    if not isinstance(items, list):
        raise CensusError('a selector on what is no list, in %s' % where)
    if sel == '*':
        return Many(items)
    if re.fullmatch(r'-?\d+', sel):
        return items[int(sel)]
    many = sel.startswith('*')
    conds = [c for c in (sel[1:] if many else sel).split('&')]
    hits = [e for e in items if all(_match(e, c, where) for c in conds)]
    if many:
        return Many(hits)
    if len(hits) != 1:
        raise CensusError('the selector [%s] matches %d elements in %s' % (sel, len(hits), where))
    return hits[0]


def follow(obj, parts, name, field):
    where = '%s :: %s' % (name, field)
    cur = obj
    for part in parts:
        m = PART.match(part)
        if not m:
            raise CensusError('part %r of the field in %s' % (part, where))
        pname, sels = m.group('name'), re.findall(r'\[([^\]]*)\]', m.group('sel'))

        def apply(o):
            o = _step_name(o, pname, where)
            for s in sels:
                if isinstance(o, Many):
                    o = Many(_flat(_step_selector(e, s, where) for e in o))
                else:
                    o = _step_selector(o, s, where)
            return o

        if isinstance(cur, Many):
            cur = Many(_flat(apply(e) for e in cur))
        else:
            cur = apply(cur)
    return cur


def _flat(seq):
    out = []
    for e in seq:
        if isinstance(e, Many):
            out.extend(e)
        else:
            out.append(e)
    return out


# --------------------------------------------------------------------------------------
# 7. Arithmetic on stored values (point 7 of the reading rule)
# --------------------------------------------------------------------------------------

def _median(seq):
    v = sorted(seq)
    n = len(v)
    if not n:
        raise CensusError('median of nothing')
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def _mean(seq):
    v = list(seq)
    return sum(v, Decimal(0)) / len(v)


def _fact(n):
    out = 1
    for i in range(2, int(n) + 1):
        out *= i
    return Decimal(out)


FORMULA_NAMES = {
    '__builtins__': {}, 'min': min, 'max': max, 'sum': sum, 'len': len, 'abs': abs,
    'sorted': sorted, 'any': any, 'all': all, 'range': range, 'int': int, 'zip': zip,
    'list': list, 'set': set, 'D': Decimal, 'median': _median, 'mean': _mean, 'fact': _fact,
    'level': lambda z: Decimal(repr(100 * math.erf(float(z) / math.sqrt(2)))),
    'sqrt': lambda v: Decimal(v).sqrt(), 'str': str, 'isinstance': isinstance, 'dict': dict,
    'enumerate': enumerate, 'True': True, 'False': False, 'None': None,
}


def compute(formula, xs):
    env = dict(FORMULA_NAMES)
    for i, x in enumerate(xs, 1):
        env['x%d' % i] = x
    env['x'] = xs[0]
    v = eval(formula, env)  # the formula comes from the table of sources of this brief
    if isinstance(v, bool):
        return v
    if isinstance(v, float):
        raise CensusError('the formula %r gives a binary float' % formula)
    if isinstance(v, int):
        v = Decimal(v)
    return v


# --------------------------------------------------------------------------------------
# 8. The reading rule
# --------------------------------------------------------------------------------------

TIE = Decimal('1e-9')


def plain(d):
    """A decimal as text, without an exponent where that stays short."""
    if not isinstance(d, Decimal):
        return str(d)
    if d.is_nan() or d.is_infinite():
        return str(d)
    if d == 0:
        return '0'
    mark = ''
    if len(d.as_tuple().digits) > 20:
        # a derived value: its first 20 significant digits, marked; the arithmetic keeps 60
        with localcontext() as ctx:
            ctx.prec = 20
            d = +d
        mark = '\u2026'
    e = d.adjusted()
    if -7 <= e <= 20:
        s = format(d, 'f')
        return s + mark
    return format(d.normalize(), 'E').replace('E', 'e') + mark


def round_to(value, num):
    """The stored value at the precision of the printed number, half away from zero.
    Returns (rounded value, unit of the last printed place)."""
    scale = Decimal(1000000) if num.get('multiplier') == 'M' else Decimal(1)
    v = value / scale
    if num['power']:
        if num.get('bare_power'):
            s = 1
        else:
            s = num['sig']
        if v == 0:
            return Decimal(0), Decimal(0)
        e = v.adjusted()
        unit = Decimal(1).scaleb(e - s + 1)
        r = v.quantize(unit, rounding=ROUND_HALF_UP)
        # the unit of the printed number itself (for the test of a tie)
        pv = num['value'] / scale
        punit = Decimal(1).scaleb(pv.adjusted() - s + 1) if pv != 0 else unit
        return r * scale, punit * scale
    unit = Decimal(1).scaleb(-num['decimals'])
    return v.quantize(unit, rounding=ROUND_HALF_UP) * scale, unit * scale


def is_tie(value, num, unit):
    """Is the stored value within 1e-9, relative, of a midpoint next to the printed value?"""
    if unit == 0:
        return False
    p = num['value']
    for mid in (p - unit / 2, p + unit / 2):
        if mid != 0 and abs(value - mid) <= TIE * abs(mid):
            return True
        if mid == 0 and value == 0:
            return True
    return False


OPS = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}


RANK = {'agrees': 0, 'agrees (tie)': 1, 'approximate, not the rounding': 2, 'does not agree': 3}


def read_against(num, codes, formula, xs):
    """Applies the reading rule. Returns (value compared at full precision, what the rule
    gives, outcome). With 'each' the number stands for several stored values and agrees if
    every one of them agrees."""
    if formula:
        v = compute(formula, xs)
    else:
        v = xs[0] if len(xs) == 1 else list(xs)
    if 'each' in codes:
        if not isinstance(v, list) or not v:
            raise CensusError("'each' needs several stored values")
        rest = [c for c in codes if c != 'each']
        got = [read_one(num, rest, e) for e in v]
        worst = max(got, key=lambda g: RANK[g[2]])[2]
        gives = []
        for g in got:
            if g[1] not in gives:
                gives.append(g[1])
        return ' ;; '.join(plain(g[0]) for g in got), ' ;; '.join(gives), worst
    v, gives, outcome = read_one(num, codes, v)
    return plain(v), gives, outcome


def read_one(num, codes, v):
    if '3min' in codes or '3max' in codes:
        if not isinstance(v, list) or not v:
            raise CensusError('point 3 needs the set of stored values')
        v = min(v) if '3min' in codes else max(v)
    if isinstance(v, list):
        raise CensusError('several stored values and no formula')
    if isinstance(v, bool):
        raise CensusError('the formula gives a truth value, not a number')
    if not isinstance(v, Decimal):
        raise CensusError('the stored value %r is no number' % (v,))
    if '8s' in codes:
        # point 8 where the file stores, not the p-values, but the share of them that lies
        # below the bound which the name of the field gives: the statement agrees if the share is 1
        gives = 'the stored share of the p-values below the bound is %s' % plain(v)
        return v, gives, ('agrees' if v == 1 else 'does not agree')
    if '5f' in codes:
        v = v * 100
    approx = '6' in codes
    bound = [c[1:] for c in codes if c in ('2<', '2<=', '2>', '2>=')]
    if '8' in codes:
        bound.append('<')
    p = num['value']
    if bound:
        op = bound[0]
        ok = OPS[op](v, p)
        gives = '%s %s %s is %s' % (plain(v), op, plain(p), 'true' if ok else 'false')
        if ok:
            return v, gives, 'agrees'
        if approx:
            r, unit = round_to(v, num)
            if r == p:
                return v, gives + '; rounds to %s' % plain(r), 'agrees'
            return v, gives, 'approximate, not the rounding'
        return v, gives, 'does not agree'
    if '4' in codes:
        ok = (v == v.to_integral_value()) and v == p
        return v, plain(v), ('agrees' if ok else ('approximate, not the rounding' if approx else 'does not agree'))
    r, unit = round_to(v, num)
    gives = plain(r)
    if is_tie(v, num, unit):
        return v, gives + ' (the stored value lies at a midpoint)', 'agrees (tie)'
    if r == p:
        return v, gives, 'agrees'
    if approx:
        return v, gives, 'approximate, not the rounding'
    return v, gives, 'does not agree'


def shown_stored(xs):
    def one(x):
        if isinstance(x, list):
            flat = [e for e in x]
            if all(isinstance(e, Decimal) for e in flat) and flat:
                if len(flat) <= 8:
                    return '[' + ', '.join(plain(e) for e in flat) + ']'
                return '%d values, from %s to %s' % (len(flat), plain(min(flat)), plain(max(flat)))
            return '%d entries' % len(flat)
        if isinstance(x, dict):
            return 'a record with %d keys' % len(x)
        return plain(x) if isinstance(x, Decimal) else str(x)
    return ' ;; '.join(one(x) for x in xs)


# --------------------------------------------------------------------------------------
# 9. The census
# --------------------------------------------------------------------------------------

def scan_texts():
    rows = []
    meta = OrderedDict()
    for key, path in TEXTS.items():
        tip = read_tip(path)
        sub = read_submitted(path)
        sents, info = sentences_of(key, tip)
        old = set()
        if sub is not None:
            old_sents, _ = sentences_of(key, sub, scoped=False)
            old = set(normal_form(s['text']) for s in old_sents)
        meta[key] = OrderedDict([('path', path), ('lines', tip.count('\n')),
                                 ('in_the_submitted_commit', sub is not None),
                                 ('sentences', len(sents))])
        meta[key].update(info)
        seen = Counter()
        n_with = n_with_new = 0
        for si, s in enumerate(sents, 1):
            text = s['text']
            toks = scan(text)
            covered = set()
            for a, b, _, _ in toks:
                covered.update(range(a, b))
            for ci, ch in enumerate(text):
                if ch.isnumeric() and ci not in covered:
                    raise CensusError('%s line %d: the character %r is in no token: %r'
                                      % (key, s['cmap'][ci][0], ch, text[max(0, ci - 30):ci + 30]))
            if not toks:
                continue
            changed = normal_form(text) not in old
            n_with += 1
            n_with_new += changed
            bhits = bound_by_pattern(text)
            for place, (a, b, cls, m) in enumerate(toks, 1):
                tok = text[a:b]
                line, col = s['cmap'][a]
                seen[(line, tok)] += 1
                kind, by = kind_of(cls, tok, m, text[:a], text[b:], text)
                rows.append({
                    'file': key, 'path': path, 'line': line, 'column': col,
                    'sentence_no': si, 'place_in_sentence': place, 'numbers_in_sentence': len(toks),
                    'printed': tok, 'occurrence_in_line': seen[(line, tok)],
                    'token_class': cls, 'kind': kind, 'kind_by': 'pattern: ' + by,
                    'num': parse_number(m) if cls == 'number' else None,
                    'sentence': text.strip(), 'in_table': s['in_table'],
                    'new_or_changed': changed, 'bound_patterns': bhits,
                    'left': text[:a], 'right': text[b:],
                })
        meta[key]['sentences_with_a_number'] = n_with
        meta[key]['of_them_new_or_changed'] = n_with_new
    return rows, meta


CONTROLS = [
    # the two controls of the block: file, line, the number as printed, words that stand
    # before it in its sentence, and the outcome that the block fixes
    ('S1', 106, '0.035', 'narrower in 19, by at most ', 'does not agree'),
    ('MS', 340, '0.755', '(\u03c1 = ', 'agrees'),
]

CENSUS_COLUMNS = [
    'file', 'path', 'line', 'column', 'sentence_no', 'place_in_sentence', 'numbers_in_sentence',
    'printed', 'occurrence_in_line', 'kind', 'kind_decided_by', 'sentence_new_or_changed',
    'sentence_states_bound_or_extreme', 'bound_decided_by', 'rule_that_asks_for_a_source',
    'source_file', 'source_field', 'stored_value', 'reading_rule', 'formula',
    'value_compared', 'what_the_rule_gives', 'outcome', 'note', 'sentence']

PENDING = 'not reached'


def census(strict=True):
    rows, meta = scan_texts()
    src = load_sources()
    by_key = dict(((r['file'], r['line'], r['printed'], r['occurrence_in_line']), r) for r in rows)
    for key, s in src.items():
        if key not in by_key:
            raise CensusError('table of sources, row %d: no number %r' % (s['_row'], key))
    # decisions of the table: kinds, and whether a sentence states a bound or an extreme
    bound_tab = {}
    for key, s in src.items():
        r = by_key[key]
        if s['kind']:
            r['kind'] = s['kind']
            r['kind_by'] = 'table of sources'
        if s['sentence_states_bound']:
            sk = (r['file'], r['sentence_no'])
            if bound_tab.get(sk, s['sentence_states_bound']) != s['sentence_states_bound']:
                raise CensusError('table of sources, row %d: the sentence is given both yes and no' % s['_row'])
            bound_tab[sk] = s['sentence_states_bound']
    store = Store()
    errors = []
    for r in rows:
        sk = (r['file'], r['sentence_no'])
        if sk in bound_tab:
            r['bound'] = bound_tab[sk] == 'yes'
            r['bound_by'] = 'table of sources'
        else:
            r['bound'] = bool(r['bound_patterns'])
            r['bound_by'] = ('pattern: ' + '; '.join(r['bound_patterns'])) if r['bound_patterns'] else 'pattern: none'
        key = (r['file'], r['line'], r['printed'], r['occurrence_in_line'])
        s = src.get(key)
        has_source = bool(s and (s['source_file'] or s['_codes']))
        none_found = bool(s and s['source_file'] in ('', '-') and 'no source found' in s['note'])
        asks = []
        if r['kind'] == 'result':
            if r['new_or_changed']:
                asks.append('(i)')
            if r['bound']:
                asks.append('(ii)')
            if not asks and has_source and not none_found:
                asks.append('(iii)')
        elif r['kind'] == 'parameter':
            if r['new_or_changed']:
                asks.append('(iv)')
        r['asks'] = asks
        r.update({'source_file': '', 'source_field': '', 'stored': '', 'rule': '', 'formula': '',
                  'compared': '', 'gives': '', 'note': (s['note'] if s else '')})
        if r['kind'] in ('citation', 'label', 'date, version or identifier'):
            r['outcome'] = 'not read'
            if has_source:
                errors.append('%s:%d %s: a source for a number that is not read' % (r['file'], r['line'], r['printed']))
            continue
        if not asks:
            r['outcome'] = 'not read' if r['kind'] == 'parameter' else 'unchanged since submission, not read again'
            if has_source and not none_found:
                errors.append('%s:%d %s: a source where no rule asks for one' % (r['file'], r['line'], r['printed']))
            continue
        if none_found:
            r['outcome'] = 'no source found'
            continue
        if not has_source:
            r['outcome'] = PENDING
            continue
        if r['num'] is None:
            errors.append('%s:%d %s: a source for a token that is no number' % (r['file'], r['line'], r['printed']))
            r['outcome'] = PENDING
            continue
        files = [f.strip() for f in s['source_file'].split(' ;; ')]
        fields = [f.strip() for f in s['source_field'].split(' ;; ')]
        if len(files) == 1 and len(fields) > 1:
            files = files * len(fields)
        if len(files) != len(fields):
            errors.append('table of sources, row %d: %d files and %d fields' % (s['_row'], len(files), len(fields)))
            r['outcome'] = PENDING
            continue
        try:
            xs = [store.get(f, fld) for f, fld in zip(files, fields)]
            compared, gives, outcome = read_against(r['num'], s['_codes'], s['formula'], xs)
        except CensusError as e:
            errors.append('table of sources, row %d (%s:%d %s): %s' % (s['_row'], r['file'], r['line'], r['printed'], e))
            r['outcome'] = PENDING
            continue
        except Exception as e:  # a fault of a field or a formula: reported with its row
            errors.append('table of sources, row %d (%s:%d %s): %s: %s' % (s['_row'], r['file'], r['line'], r['printed'], type(e).__name__, e))
            r['outcome'] = PENDING
            continue
        r.update({'source_file': ' ;; '.join(f.replace(BG_PREFIX, BG_SHOWN) for f in files),
                  'source_field': s['source_field'], 'stored': shown_stored(xs),
                  'rule': ', '.join(s['_codes']), 'formula': s['formula'],
                  'compared': compared, 'gives': gives, 'outcome': outcome})
    if errors and strict:
        raise CensusError('%d faults:\n  ' % len(errors) + '\n  '.join(errors))
    return rows, meta, src, store, errors


def table_text(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(CENSUS_COLUMNS)
    for r in rows:
        w.writerow([
            r['file'], r['path'], r['line'], r['column'], r['sentence_no'], r['place_in_sentence'],
            r['numbers_in_sentence'], r['printed'], r['occurrence_in_line'], r['kind'],
            r['kind_by'], 'yes' if r['new_or_changed'] else 'no', 'yes' if r['bound'] else 'no',
            r['bound_by'], ' '.join(r['asks']), r['source_file'], r['source_field'], r['stored'],
            r['rule'], r['formula'], r['compared'], r['gives'], r['outcome'], r['note'],
            r['sentence']])
    return buf.getvalue()


def counts_text(rows, meta, src):
    import hashlib
    out = OrderedDict()
    out['what'] = ('Revision brief 12: the numbers of the four texts read against the stored values; '
                   'the counts of brief12_numbers_census.csv')
    out['rules'] = 'analysis/redteam/revision/PLAN.md, block "Brief 12 (issued 2026-12-14)"'
    out['submitted_commit'] = SUBMITTED
    out['texts'] = OrderedDict()
    for key, path in TEXTS.items():
        m = OrderedDict(meta[key])
        m['md5'] = hashlib.md5((ROOT / path).read_bytes()).hexdigest()
        out['texts'][key] = m
    out['table_of_sources'] = OrderedDict([
        ('file', 'analysis/redteam/revision/' + SOURCES.name),
        ('rows', len(src)),
        ('sha256', hashlib.sha256(SOURCES.read_bytes()).hexdigest() if SOURCES.exists() else None)])
    out['numbers'] = len(rows)
    used_outcomes = list(OUTCOMES) + ([PENDING] if any(r['outcome'] == PENDING for r in rows) else [])
    tot = Counter(r['outcome'] for r in rows)
    out['by_outcome'] = OrderedDict((o, tot[o]) for o in used_outcomes)
    out['by_kind'] = OrderedDict((k, sum(1 for r in rows if r['kind'] == k)) for k in KINDS)
    out['by_file'] = OrderedDict()
    for key in TEXTS:
        sub = [r for r in rows if r['file'] == key]
        c = Counter((r['kind'], r['outcome']) for r in sub)
        t = OrderedDict()
        t['numbers'] = len(sub)
        t['in_new_or_changed_sentences'] = sum(1 for r in sub if r['new_or_changed'])
        t['in_sentences_that_state_a_bound_or_an_extreme'] = sum(1 for r in sub if r['bound'])
        t['by_outcome'] = OrderedDict((o, sum(c[(k, o)] for k in KINDS)) for o in used_outcomes)
        t['kind_against_outcome'] = OrderedDict(
            (k, OrderedDict((o, c[(k, o)]) for o in used_outcomes if c[(k, o)])) for k in KINDS)
        asks = Counter(a for r in sub for a in r['asks'])
        t['numbers_for_which_a_rule_asks_a_source'] = OrderedDict(
            (a, asks[a]) for a in ('(i)', '(ii)', '(iii)', '(iv)'))
        out['by_file'][key] = t
    ctl = []
    for f, line, printed, before, want in CONTROLS:
        hits = [r for r in rows if r['file'] == f and r['line'] == line and r['printed'] == printed
                and r['left'].endswith(before)]
        got = hits[0]['outcome'] if len(hits) == 1 else 'found %d times' % len(hits)
        ctl.append(OrderedDict([('file', f), ('line', line), ('printed', printed),
                                ('outcome_fixed_by_the_block', want), ('outcome', got),
                                ('as_fixed', got == want)]))
    out['controls'] = ctl
    return json.dumps(out, indent=1, ensure_ascii=False) + '\n'


def worklist(rows, spec, only_open=False):
    m = re.fullmatch(r'(\w+)(?::(\d+)(?:-(\d+))?)?', spec)
    key, a, b = m.group(1), int(m.group(2) or 1), int(m.group(3) or m.group(2) or 10 ** 9)
    last = None
    for r in rows:
        if r['file'] != key or not (a <= r['line'] <= b):
            continue
        sk = r['sentence_no']
        if sk != last:
            last = sk
            sub = [q for q in rows if q['file'] == key and q['sentence_no'] == sk]
            if only_open and not any(q['outcome'] == PENDING for q in sub):
                continue
            print('\n%s:%d s%d [%s]%s %s' % (key, r['line'], sk, 'new' if r['new_or_changed'] else 'same',
                                            ' [bound: %s]' % r['bound_by'].replace('pattern: ', '') if r['bound'] else '',
                                            r['sentence']))
            for q in sub:
                short = {'citation': 'cit', 'label': 'lab', 'date, version or identifier': 'id',
                         'parameter': 'PAR', 'result': 'RES'}[q['kind']]
                if q['kind'] in ('citation', 'label', 'date, version or identifier'):
                    continue
                print('   %s:%d %s#%d  %s  %s  | %s' % (key, q['line'], q['printed'], q['occurrence_in_line'], short,
                                                      q['outcome'] if q['outcome'] != PENDING else 'OPEN',
                                                      (q['gives'] or '')[:70]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true', help='make the census again and compare it with the two files')
    ap.add_argument('--worklist', metavar='FILE[:FROM[-TO]]', help='a working view of the numbers of some lines')
    ap.add_argument('--open', action='store_true', help='with --worklist: only sentences with a number not yet reached')
    ap.add_argument('--loose', action='store_true', help='a working run: faults of the table are listed, not fatal')
    args = ap.parse_args()
    try:
        rows, meta, src, store, errors = census(strict=not (args.loose or args.worklist))
    except CensusError as e:
        print('STOP: %s' % e)
        return 2
    for e in errors:
        print('fault: ' + e)
    if args.worklist:
        worklist(rows, args.worklist, args.open)
        return 0
    table, counts = table_text(rows), counts_text(rows, meta, src)
    if args.check:
        ok = True
        for path, text in ((OUT_CSV, table), (OUT_JSON, counts)):
            same = path.exists() and path.read_text(encoding='utf-8') == text
            print('%s: %s' % (path.name, 'as made again' if same else 'DIFFERS from the census made again'))
            ok = ok and same
        c = json.loads(counts)
        for k in c['controls']:
            print('control %s line %d, %s: %s (fixed by the block: %s)' % (k['file'], k['line'], k['printed'], k['outcome'], k['outcome_fixed_by_the_block']))
            ok = ok and k['as_fixed']
        print('numbers: %d; by outcome: %s' % (c['numbers'], '; '.join('%s %d' % kv for kv in c['by_outcome'].items())))
        print('CHECK ' + ('OK' if ok else 'FAILED'))
        return 0 if ok else 1
    c = json.loads(counts)
    if not args.loose:
        if not all(k['as_fixed'] for k in c['controls']):
            for k in c['controls']:
                print('control %s line %d, %s: %s (fixed by the block: %s)' % (k['file'], k['line'], k['printed'], k['outcome'], k['outcome_fixed_by_the_block']))
            print('STOP: a control has another outcome than the block fixes; such a census is not used, and the two files are not written')
            return 3
        OUT_CSV.write_text(table, encoding='utf-8')
        OUT_JSON.write_text(counts, encoding='utf-8')
    print('numbers: %d' % c['numbers'])
    for key in TEXTS:
        print('%-5s %s' % (key, '; '.join('%s %d' % kv for kv in c['by_file'][key]['by_outcome'].items() if kv[1])))
    for k in c['controls']:
        print('control %s line %d, %s: %s (fixed by the block: %s)' % (k['file'], k['line'], k['printed'], k['outcome'], k['outcome_fixed_by_the_block']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
