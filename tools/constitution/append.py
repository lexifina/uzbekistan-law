"""Appends the Constitution of the Republic of Uzbekistan (2023) to the uzbekistan-law repository (append-only: new
commits on top of the current HEAD, nothing rewritten).

    python -X utf8 tools/constitution/append.py --repo DIR --src DIR [--offline] [--dry-run]

The text comes from Lex.uz, the National Database of Legislation of the Republic of Uzbekistan (document 6445145).
Lex.uz serves each edition as one HTML page per language; the edition in force on a day is the same URL with
?ONDATE=DD.MM.YYYY. Six pages are read (three texts, two editions), saved in --src (fetched unless --offline):

    uz       Uzbek, Latin script     https://lex.uz/docs/-6445145
    uz-cyrl  Uzbek, Cyrillic script  https://lex.uz/docs/6445145   (the text Lex.uz links to as official)
    ru       Russian                 https://lex.uz/docs/6445147

Each page is parsed by its element classes: ACT_TITLE, TEXT_CENTER (adoption note), TEXT_BOLD_CENTER + ACT_TEXT
(preamble), TEXT_HEADER_DEFAULT (part and chapter headings), CLAUSE_DEFAULT (article heading), ACT_TEXT (paragraphs)
and CHANGES_ORIGINS (amendment notes; on the Russian page these are Lex.uz comments that begin "Неофициальный
перевод"). Classification tags, cross-reference comments and page furniture are dropped. Superscripts stay as <sup>.

It writes constitution/<lang>/preamble.md and constitution/<lang>/article-NNN.md (one file per modda/статья, with its
part and chapter heading under the title), plus constitution/README.md, and makes one commit per edition:

1. the Constitution as adopted by the referendum of 30 April 2023, in force 1 May 2023 (?ONDATE=01.05.2023);
2. as amended by Constitutional Law OʻRQ-1158 of 13 July 2026 "On the Tashkent International Financial Centre"
   (art. 34(1): articles 15, 109, 131, 134 and 151), in force 25 July 2026 (the current text).

Commits are dated noon Asia/Tashkent on the in-force day, authored by the enacting or amending act with an .invalid
address, and carry In-force, Source and Kind trailers; the committer is Lexifina. An edition whose commit subject is already in
the history is skipped, so a re-run on an up-to-date repository makes no commit. The script refuses to run on a dirty
constitution/ tree and never pushes.
"""
import argparse
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

LEX = 'https://lex.uz'
DOCS = {'uz': '/docs/-6445145', 'uz-cyrl': '/docs/6445145', 'ru': '/docs/6445147'}
LANG_NAMES = {'uz': 'Uzbek (Latin script)', 'uz-cyrl': 'Uzbek (Cyrillic script)', 'ru': 'Russian'}
LABELS = {'uz': ('Boʻlim', 'Bob'), 'uz-cyrl': ('Бўлим', 'Боб'), 'ru': ('Раздел', 'Глава')}
COMMITTER = ('Lexifina', 'uzbekistan-law@lexifina.com')
TZ = '+05:00'  # Asia/Tashkent, no DST

EDITIONS = [
    {
        'key': '2023',
        'ondate': '01.05.2023',
        'in_force': '2023-05-01',
        'author': ('Constitution of the Republic of Uzbekistan (2023)', 'constitution-2023@lex.uz.invalid'),
        'subject': 'Constitution of the Republic of Uzbekistan, as adopted by the referendum of 30 April 2023',
        'body': ('The new Constitution of the Republic of Uzbekistan, adopted by the referendum of 30 April 2023 and '
                 'promulgated by Constitutional Law OʻRQ-837 of 1 May 2023 (National Database of Legislation, '
                 '01.05.2023, 03/23/837/0241), in force 1 May 2023. Preamble and 155 articles in six parts and 27 '
                 'chapters, in Uzbek (Latin and Cyrillic script) and Russian: the edition Lex.uz serves for '
                 '1 May 2023. Also adds tools/constitution/append.py, which rebuilds these commits.'),
        'version': 'original text, as adopted by the referendum of 30 April 2023',
        'publication': '01.05.2023, No. 03/23/837/0241',
        'extra_trailers': [],
    },
    {
        'key': '2026',
        'ondate': None,
        'in_force': '2026-07-25',
        'author': ('Constitutional Law OʻRQ-1158 of 2026-07-13', 'cl-2026-07-13@lex.uz.invalid'),
        'subject': 'Constitution of the Republic of Uzbekistan: Constitutional Law OʻRQ-1158 of 13 July 2026',
        'body': ('Article 34(1) of Constitutional Law OʻRQ-1158 of 13 July 2026 "On the Tashkent International '
                 'Financial Centre" (National Database of Legislation, 14.07.2026, 03/26/1158/0727), in force 25 July '
                 '2026: article 15 part 2 restated (a special legal regime may be set for separate territories by '
                 'constitutional law), article 109 part 1 item 24 restated and item 24-1 added (the Administration '
                 'of the President), article 131 gains a new part 2 (specialised courts in a territory with a special '
                 'legal regime), article 134 part 1 and article 151 part 3 restated. The current text on Lex.uz '
                 '(no later amendment as of 9 December 2026); Lex.uz marks the Russian wording of these changes as '
                 'an unofficial translation.'),
        'version': 'as amended by Constitutional Law OʻRQ-1158 of 13 July 2026 (current text)',
        'publication': '01.05.2023, No. 03/23/837/0241; 14.07.2026, No. 03/26/1158/0727',
        'extra_trailers': ['Amended-by: https://lex.uz/docs/8323797'],
    },
]

BLOCK = re.compile(r'<div class="([A-Z_]+)(?: lx_elem| lx_no_select)?"[^>]*>')
TOOLBAR = re.compile(r'<div class="lx_elem2">.*?</div></div>', re.S)


def url(lang, ed):
    u = LEX + DOCS[lang]
    return u + f'?ONDATE={ed["ondate"]}' if ed['ondate'] else u


def fetch(src, offline):
    src.mkdir(parents=True, exist_ok=True)
    for ed in EDITIONS:
        for lang in DOCS:
            f = src / f'{lang}-{ed["key"]}.html'
            if offline or f.exists():
                continue
            req = urllib.request.Request(url(lang, ed).replace(' ', '%20'), headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                f.write_bytes(r.read())
            print('fetched', f.name, f.stat().st_size)


def clean(frag):
    frag = TOOLBAR.sub('', frag)
    frag = re.sub(r'<br\s*/?>', ' ', frag)
    frag = re.sub(r'<sup>(.*?)</sup>', lambda m: '\x01' + m.group(1) + '\x02', frag, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', frag)).replace('\xa0', ' ')
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s*\x01\s*', '<sup>', t)
    t = re.sub(r'\s*\x02', '</sup>', t)
    return t


def parse(s, lang):
    a = s.rfind('<div', 0, s.find('class="ACT_TITLE'))
    b = s.find('class="PUBLICATION_ORIGIN')
    ms = [m for m in BLOCK.finditer(s, a, b + 1) if m.group(1) != 'lx_elem2']
    doc = {'title': '', 'intro': [], 'preamble_head': '', 'preamble': [], 'articles': [], 'origin': ''}
    part = chapter = None
    for k, m in enumerate(ms):
        c = m.group(1)
        end = ms[k + 1].start() if k + 1 < len(ms) else s.rfind('<div', 0, b)
        t = clean(s[m.end():end])
        art = doc['articles'][-1] if doc['articles'] else None
        if c == 'ACT_TITLE':
            doc['title'] = t
        elif c == 'TEXT_CENTER':
            doc['intro'].append(t)
        elif c == 'TEXT_BOLD_CENTER':
            doc['preamble_head'] = t
        elif c == 'TEXT_HEADER_DEFAULT':
            if re.search(r'РАЗДЕЛ|БЎЛИМ|BOʻLIM', t):
                part, chapter = t, None
            else:
                chapter = t
        elif c == 'CLAUSE_DEFAULT':
            n = int(re.search(r'\d+', t).group())
            doc['articles'].append({'n': n, 'label': t.rstrip('.'), 'part': part, 'chapter': chapter, 'body': []})
        elif c == 'ACT_TEXT' and t:
            (art['body'] if art else doc['preamble']).append(('p', t))
        elif c == 'CHANGES_ORIGINS' and t:
            art['body'].append(('note', t))
        elif c == 'COMMENTLEXUZ' and lang == 'ru' and art is not None:
            t = re.sub(r'^Комментарий LexUz\s*', '', t)
            if t.startswith('Неофициальный перевод'):
                art['body'].append(('note', t))
    nums = [x['n'] for x in doc['articles']]
    if nums != list(range(1, len(nums) + 1)):
        sys.exit(f'{lang}: article numbers out of sequence')
    o = s[b:s.find('</div>', b)]
    doc['origin'] = clean(o[o.find('>') + 1:])
    return doc


def render(doc, lang):
    files = {}
    pre = [f'# {doc["title"]}', ''] + [x + '\n' for x in doc['intro']] + [f'## {doc["preamble_head"]}', '']
    pre += [t + '\n' for _, t in doc['preamble']]
    files['preamble.md'] = '\n'.join(pre).rstrip('\n') + '\n'
    lp, lc = LABELS[lang]
    for x in doc['articles']:
        out = [f'# {x["label"]}', f'{lp}: {x["part"]}']
        if x['chapter']:
            out.append(f'{lc}: {x["chapter"]}')
        out.append('')
        for kind, t in x['body']:
            out += [('> ' + t) if kind == 'note' else t, '']
        files[f'article-{x["n"]:03d}.md'] = '\n'.join(out).rstrip('\n') + '\n'
    return files


def readme(ed, docs, shas, n_articles):
    lines = [
        '# Constitution of the Republic of Uzbekistan',
        '',
        f'The Constitution of the Republic of Uzbekistan adopted by the referendum of 30 April 2023, in force 1 May 2023; '
        f'this edition: {ed["version"]}, in force {ed["in_force"]}.',
        '',
        'Official text from Lex.uz, the National Database of Legislation of the Republic of Uzbekistan '
        f'(retrieved 2026-12-09). Published there: {ed["publication"]}.',
        '',
        '| Folder | Language | Source |',
        '|---|---|---|',
    ]
    for lang in DOCS:
        lines.append(f'| `{lang}/` | {LANG_NAMES[lang]} | {url(lang, ed)} |')
    lines += [
        '',
        'Lex.uz keeps the Uzbek text in Cyrillic script as the official text and serves a Latin-script edition of it; '
        'the Russian text is the Lex.uz Russian version. Each folder holds `preamble.md` (title, adoption note and '
        f'preamble) and `article-001.md` to `article-{n_articles:03d}.md`, one per article, with the part and chapter '
        'headings under the title. Amendment notes are kept as quoted lines after the paragraph they concern. '
        'Classification tags and Lex.uz cross-reference comments are left out.',
        '',
        'Rebuild with `python -X utf8 tools/constitution/append.py --repo . --src <dir>`.',
        '',
        'SHA-256 of the source pages as retrieved (Lex.uz pages carry dynamic parts, so a later fetch can differ) and of '
        'the extracted text of each folder:',
        '',
        '| Folder | Page SHA-256 | Text SHA-256 |',
        '|---|---|---|',
    ]
    for lang in DOCS:
        lines.append(f'| `{lang}/` | `{shas[lang][0]}` | `{shas[lang][1]}` |')
    return '\n'.join(lines) + '\n'


def git(repo, *args, env=None, inp=None):
    r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, encoding='utf-8', env=env,
                       input=inp)
    if r.returncode:
        sys.exit(f'git {" ".join(args)}: {r.stderr.strip()}')
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--src', required=True, help='folder for the downloaded Lex.uz pages')
    ap.add_argument('--offline', action='store_true', help='read the pages already in --src')
    ap.add_argument('--dry-run', action='store_true', help='write the files of each edition but do not commit')
    a = ap.parse_args()
    repo, src = Path(a.repo).resolve(), Path(a.src).resolve()
    fetch(src, a.offline)
    if git(repo, 'status', '--porcelain', '--', 'constitution').strip():
        sys.exit('constitution/ has uncommitted changes')
    me = Path(__file__).resolve()
    tool = repo / 'tools' / 'constitution' / 'append.py'
    done = set(git(repo, 'log', '--format=%s').splitlines())
    for ed in EDITIONS:
        if ed['subject'] in done:
            print(ed['key'], 'already committed')
            continue
        docs, shas, files = {}, {}, {}
        for lang in DOCS:
            raw = (src / f'{lang}-{ed["key"]}.html').read_bytes()
            docs[lang] = parse(raw.decode('utf-8'), lang)
            fs = render(docs[lang], lang)
            files.update({f'{lang}/{k}': v for k, v in fs.items()})
            text = ''.join(fs[k] for k in sorted(fs)).encode('utf-8')
            shas[lang] = (hashlib.sha256(raw).hexdigest(), hashlib.sha256(text).hexdigest())
        counts = {len(d['articles']) for d in docs.values()}
        if len(counts) != 1:
            sys.exit(f'{ed["key"]}: article counts differ between languages')
        files['README.md'] = readme(ed, docs, shas, counts.pop())
        root = repo / 'constitution'
        if root.exists():
            shutil.rmtree(root)
        for k, v in files.items():
            p = root / k
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(v.encode('utf-8'))
        if me != tool.resolve():
            tool.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(me, tool)
        git(repo, 'add', '-A', '--', 'constitution', 'tools/constitution')
        if not git(repo, 'diff', '--cached', '--name-only').strip():
            print(ed['key'], 'already committed')
            continue
        if a.dry_run:
            print(ed['key'], 'dry run:', len(files), 'files written, not committed')
            git(repo, 'reset', '-q')
            return
        srcs = [f'Source: {url(lang, ed)}' for lang in DOCS]
        msg = '\n'.join([ed['subject'], '', ed['body'], '', f'In-force: {ed["in_force"]}', *srcs,
                         *ed['extra_trailers'], 'Kind: constitution']) + '\n'
        date = f'{ed["in_force"]}T12:00:00{TZ}'
        env = dict(os.environ, GIT_AUTHOR_NAME=ed['author'][0], GIT_AUTHOR_EMAIL=ed['author'][1],
                   GIT_AUTHOR_DATE=date, GIT_COMMITTER_NAME=COMMITTER[0], GIT_COMMITTER_EMAIL=COMMITTER[1],
                   GIT_COMMITTER_DATE=date)
        git(repo, '-c', f'user.name={COMMITTER[0]}', '-c', f'user.email={COMMITTER[1]}', 'commit', '-q', '-F', '-',
            env=env, inp=msg)
        print(ed['key'], git(repo, 'rev-parse', 'HEAD').strip())


if __name__ == '__main__':
    main()
