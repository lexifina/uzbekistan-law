"""Adds the Constitution of the Republic of Uzbekistan of 8 December 1992 (replaced on 1 May 2023), in every edition
Lex.uz serves, to the uzbekistan-law repository as constitution/1992/ (append-only: one new commit per edition).

    python -X utf8 tools/constitution/history_1992.py --repo DIR --src DIR [--offline] [--dry-run]

Lex.uz, the National Database of Legislation, serves each edition of the 1992 Constitution at
https://lex.uz/docs/<id>?ONDATE=DD.MM.YYYY: Uzbek in Cyrillic script (20596), Uzbek in Latin script (-20596) and
Russian (35869). The pages are saved in --src (fetched unless --offline) and parsed by their element classes, as
append.py does for the 2023 Constitution (ACT_FORM title, TEXT_HEADER_DEFAULT preamble/part/chapter headings,
CLAUSE_DEFAULT article headings, ACT_TEXT paragraphs, CHANGES_ORIGINS amendment notes). Each edition is written to
constitution/1992/<lang>/preamble.md and article-NNN.md and committed, oldest first, dated noon Asia/Tashkent on the
edition's date (the day the amending law took effect), authored by the amending law.

Repairs, each checked by the script:
- The editions of 27 January 2005 show the heading of Article 109 as an empty element; the article is labelled 109
  when it is the only gap between Articles 108 and 110.
- The Russian editions of 2008-01-01 to 2011-12-28 show Article 93 item 24 in the wording of Law ZRU-366 of
  16 April 2014, with that law's note. Any paragraph followed by a note citing a law dated after the edition is
  replaced by the same paragraph of the preceding edition and the note dropped (the Uzbek editions show the
  pre-2014 wording until 2014).
- The edition of 9 February 2021 is read from the current page (no ?ONDATE): with ?ONDATE=09.02.2021 Lex.uz omits
  the changes of Law ZRU-671 of 8 February 2021, published and in force on 9 February 2021.
- The edition of 1 July 2004 is not used: its pages lack Articles 76 and 78-88 (chapter XVIII), so it is not a
  complete text; the 2003 amendments are recorded with the edition of 27 January 2005. The Russian-only edition of
  26 February 2005 makes no change and is not committed.

The 2023 Constitution in constitution/<lang>/ is not touched.
"""
import argparse
import datetime as dt
import hashlib
import importlib.util
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('append2023', HERE / 'append.py')
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

DOCS = {'uz-cyrl': '20596', 'uz': '-20596', 'ru': '35869'}
NAMES = {'uz-cyrl': 'Uzbek (Cyrillic script)', 'uz': 'Uzbek (Latin script)', 'ru': 'Russian'}
COMMITTER = ('Lexifina', 'uzbekistan-law@lexifina.com')
TZ = '+05:00'
LAW = 'Law of the Republic of Uzbekistan No. {n} of {d}'
EDITIONS = [  # (edition date, author name, author email, what changed)
    ('1992-12-08', 'Constitution of the Republic of Uzbekistan (1992)', 'constitution-1992@lex.uz.invalid',
     'Constitution of the Republic of Uzbekistan, adopted by the Supreme Council on 8 December 1992'),
    ('1994-01-24', LAW.format(n='989-XII', d='1993-12-28'), 'law-1993-12-28-989-xii@lex.uz.invalid', 'Article 77 part 1'),
    ('2005-01-27', LAW.format(n='470-II', d='2003-04-24'), 'law-2003-04-24-470-ii@lex.uz.invalid',
     'bicameral Oliy Majlis (Articles 76-88 and related articles)'),
    ('2008-01-01', LAW.format(n='ZRU-89', d='2007-04-11'), 'zru-89@lex.uz.invalid', 'Articles 89, 93 item 15, 102 part 2'),
    ('2009-07-01', LAW.format(n='ZRU-194', d='2008-12-25'), 'zru-194@lex.uz.invalid', 'Article 77'),
    ('2011-04-19', LAW.format(n='ZRU-284', d='2011-04-18'), 'zru-284@lex.uz.invalid', 'Articles 78, 80, 93, 96, 98'),
    ('2011-12-28', LAW.format(n='ZRU-305', d='2011-12-12'), 'zru-305@lex.uz.invalid', 'Article 90'),
    ('2014-04-17', LAW.format(n='ZRU-366', d='2014-04-16'), 'zru-366@lex.uz.invalid', 'Articles 32, 78, 93, 98, 103, 117'),
    ('2017-04-07', LAW.format(n='ZRU-426', d='2017-04-06'), 'zru-426@lex.uz.invalid', 'judicial and related articles'),
    ('2017-06-01', LAW.format(n='ZRU-430', d='2017-05-31'), 'zru-430@lex.uz.invalid', 'Articles 80, 93, 108, 109'),
    ('2017-08-30', LAW.format(n='ZRU-439', d='2017-08-29'), 'zru-439@lex.uz.invalid', 'Articles 99, 102'),
    ('2018-10-16', LAW.format(n='ZRU-498', d='2018-10-15'), 'zru-498@lex.uz.invalid', 'Article 105'),
    ('2019-02-19', LAW.format(n='ZRU-522', d='2019-02-18'), 'zru-522@lex.uz.invalid', 'Articles 80, 93'),
    ('2019-04-01', LAW.format(n='ZRU-527', d='2019-03-05'), 'zru-527@lex.uz.invalid', 'Articles 79, 93 and one more'),
    ('2019-09-05', LAW.format(n='ZRU-563', d='2019-09-04'), 'zru-563@lex.uz.invalid', 'Articles 96, 117'),
    ('2021-02-09', 'Laws of the Republic of Uzbekistan Nos. ZRU-670 and ZRU-671 of 2021-02-08', 'zru-670-671@lex.uz.invalid', ''),
]
M = {'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4, 'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
     'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12}


def ondate(d):
    return '.'.join(reversed(d.split('-')))


def url(lang, d):
    # The last edition (2021-02-09) is the current page: with ?ONDATE=09.02.2021 Lex.uz omits the changes of
    # Law ZRU-671, published and in force the same day.
    u = f'https://lex.uz/docs/{DOCS[lang]}'
    return u if d == EDITIONS[-1][0] else f'{u}?ONDATE={ondate(d)}'


def page(src, lang, d, offline):
    f = src / (f'{lang}-current.html' if d == EDITIONS[-1][0] else f'{lang}-{d}.html')
    if not f.exists():
        if offline:
            sys.exit(f'missing {f}')
        req = urllib.request.Request(url(lang, d), headers={'User-Agent': 'Mozilla/5.0'})
        f.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return f.read_bytes()


def parse(s, lang):
    a = s.rfind('<div', 0, s.find('class="ACT_FORM'))
    b = s.find('class="PUBLICATION_ORIGIN')
    ms = list(A.BLOCK.finditer(s, a, b + 1))
    doc = {'title': '', 'intro': [], 'preamble_head': '', 'preamble': [], 'articles': [], 'origin': ''}
    part = chapter = None
    for k, m in enumerate(ms):
        c = m.group(1)
        end = ms[k + 1].start() if k + 1 < len(ms) else s.rfind('<div', 0, b)
        t = A.clean(s[m.end():end])
        art = doc['articles'][-1] if doc['articles'] else None
        if c == 'BY_DEFAULT' and re.fullmatch(r'(Статья \d+|\d+-модда|\d+-modda)\.?', t):
            c = 'CLAUSE_DEFAULT'
        if c == 'BY_DEFAULT' and not t and art is not None and k + 1 < len(ms) and ms[k + 1].group(1) == 'ACT_TEXT':
            doc['articles'].append({'n': None, 'label': None, 'part': part, 'chapter': chapter, 'body': []})
            continue
        if c == 'ACT_FORM':
            doc['title'] = t
        elif c == 'TEXT_HEADER_DEFAULT':
            if not doc['preamble_head'] and not art and part is None and not re.search(r'РАЗДЕЛ|БЎЛИМ|BO.LIM', t, re.I):
                doc['preamble_head'] = t
            elif re.search(r'РАЗДЕЛ|БЎЛИМ|BO.LIM', t, re.I):
                part, chapter = t, None
            else:
                chapter = t
        elif c == 'CLAUSE_DEFAULT':
            n = int(re.search(r'\d+', t).group())
            doc['articles'].append({'n': n, 'label': t.rstrip('.'), 'part': part, 'chapter': chapter, 'body': []})
        elif c == 'ACT_TEXT' and t:
            (art['body'] if art else doc['preamble']).append(('p', t))
        elif c == 'CHANGES_ORIGINS' and t:
            (art['body'] if art else doc['preamble']).append(('note', t))
        elif c == 'COMMENTLEXUZ' and lang == 'ru' and art is not None:
            t = re.sub(r'^Комментарий LexUz\s*', '', t)
            if t.startswith('Неофициальный перевод'):
                art['body'].append(('note', t))
    fixed = []
    for x in doc['articles']:
        if x['n'] is None:
            p = fixed[-1]
            p['body'].extend(x['body']) if not x['body'] else None
            fixed.append(x)
            continue
        fixed.append(x)
    out = []
    for i, x in enumerate(fixed):
        if x['n'] is None:
            p, q = out[-1], next((y for y in fixed[i + 1:] if y['n'] is not None), None)
            if q is not None and q['n'] == p['n'] + 2:
                x['n'] = p['n'] + 1
                x['label'] = re.sub(r'\d+', str(x['n']), p['label'], count=1)
                out.append(x)
            else:
                p['body'].extend(x['body'])
            continue
        out.append(x)
    doc['articles'] = out
    nums = [x['n'] for x in doc['articles']]
    assert nums == list(range(1, len(nums) + 1)), (lang, [(i + 1, x) for i, x in enumerate(nums) if x != i + 1][:3])
    o = s[b:s.find('</div>', b)]
    doc['origin'] = A.clean(o[o.find('>') + 1:])
    return doc


def future_note(t, ed):
    for dd, mm, yy in re.findall(r'от (\d+) (\w+) (\d{4})', t):
        if mm in M and dt.date(int(yy), M[mm], int(dd)).isoformat() >= ed:
            return True
    return False


def repair(doc, prev, ed):
    """Paragraph followed by a note citing a later law -> the same paragraph of the preceding edition."""
    n = 0
    for a in doc['articles']:
        body = a['body']
        for i in range(len(body) - 1, 0, -1):
            if body[i][0] == 'note' and future_note(body[i][1], ed):
                lead = re.match(r'\S+', body[i - 1][1]).group()
                old = [t for k, t in prev['articles'][a['n'] - 1]['body'] if k == 'p' and t.split(' ', 1)[0] == lead]
                assert len(old) == 1, (a['n'], lead)
                body[i - 1] = ('p', old[0])
                del body[i]
                n += 1
    return n


def git(repo, *args, env=None):
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, text=True,
                          encoding='utf-8', env=env).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--src', required=True, type=Path)
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    a.src.mkdir(parents=True, exist_ok=True)
    base = a.repo / 'constitution' / '1992'
    prev = {}
    shas = []
    for k, (ed, an, ae, what) in enumerate(EDITIONS):
        changed, arts = 0, set()
        for lang in DOCS:
            raw = page(a.src, lang, ed, a.offline)
            shas.append((lang, ed, hashlib.sha256(raw).hexdigest()))
            doc = parse(raw.decode('utf-8'), lang)
            fixed = repair(doc, prev[lang], ed) if lang in prev else 0
            if fixed:
                print(f'{ed} {lang}: {fixed} paragraph(s) taken from the preceding edition')
            prev[lang] = doc
            files = A.render(doc, lang)
            assert len(doc['articles']) == 128, (ed, lang)
            d = base / lang
            d.mkdir(parents=True, exist_ok=True)
            for name, text in files.items():
                f = d / name
                if not f.exists() or f.read_text(encoding='utf-8') != text:
                    f.write_text(text, encoding='utf-8', newline='\n')
                    changed += 1
                    if name.startswith('article-'):
                        arts.add(int(name[8:11]))
        if k == 0:
            write_readme(base)
        else:
            assert arts, ed
            what = 'Article' + ('s ' if len(arts) > 1 else ' ') + ', '.join(str(x) for x in sorted(arts))
        (base / 'SOURCES.sha256').write_text(''.join(f'{s}  {l}-{e}.html\n' for l, e, s in shas), encoding='utf-8', newline='\n')
        git(a.repo, 'add', '--', str(base), 'tools/constitution/history_1992.py')
        first = k == 0
        subject = ('Constitution of the Republic of Uzbekistan (1992), as adopted on 8 December 1992' if first else
                   f'Constitution of the Republic of Uzbekistan (1992): {an}')
        body = (f'The edition of the 1992 Constitution that Lex.uz serves for {ed}: {what}. Preamble and 128 articles in '
                'Uzbek (Cyrillic and Latin script) and Russian under constitution/1992/. The 1992 Constitution was '
                'replaced by the Constitution of 2023 (constitution/) on 1 May 2023.')
        trailers = [f'In-force: {ed}'] + [f'Source: {url(l, ed)}' for l in DOCS]
        trailers.append('Kind: ' + ('constitution' if first else 'amendment'))
        msg = subject + '\n\n' + body + '\n\n' + '\n'.join(trailers)
        print(ed, 'files changed:', changed)
        if a.dry_run:
            git(a.repo, 'reset', '-q')
            continue
        env = dict(os.environ, GIT_AUTHOR_NAME=an, GIT_AUTHOR_EMAIL=ae, GIT_AUTHOR_DATE=f'{ed}T12:00:00{TZ}',
                   GIT_COMMITTER_NAME=COMMITTER[0], GIT_COMMITTER_EMAIL=COMMITTER[1],
                   GIT_COMMITTER_DATE=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00'))
        git(a.repo, '-c', f'user.name={COMMITTER[0]}', '-c', f'user.email={COMMITTER[1]}', 'commit', '-q', '-m', msg, env=env)


def write_readme(base):
    rows = '\n'.join(f'| {e} | {an} |' for e, an, _, w in EDITIONS)
    (base / 'README.md').write_text(
        '# Constitution of the Republic of Uzbekistan of 8 December 1992\n\n'
        'Replaced by the Constitution of 2023 (`constitution/`) on 1 May 2023. This folder holds every edition of the '
        '1992 Constitution from Lex.uz, the National Database of Legislation of the Republic of Uzbekistan, one git '
        'commit per edition, dated on the edition date: Uzbek in Cyrillic script (`uz-cyrl/`, '
        '<https://lex.uz/docs/20596>), Uzbek in Latin script (`uz/`, <https://lex.uz/docs/-20596>) and Russian '
        '(`ru/`, <https://lex.uz/docs/35869>). One file per article; the amendment notes Lex.uz prints are kept as '
        'quoted lines. Retrieved 2026-12-10.\n\n'
        '| Edition | Act |\n| --- | --- |\n' + rows + '\n\n'
        'Not used: the edition of 1 July 2004 (its pages lack Articles 76 and 78-88) and the Russian-only edition of '
        '26 February 2005 (no change). The 2021-02-09 edition is read from the current page without ?ONDATE, because '
        'Lex.uz omits the changes of Law ZRU-671 (published and in force on 9 February 2021) from ?ONDATE=09.02.2021. Repairs: Article 109 heading restored in the 2005 edition; Russian Article 93 '
        'item 24 in the 2008-2011 editions taken from the preceding edition (Lex.uz shows the 2014 wording there). '
        'sha256 of the source pages: `SOURCES.sha256`. Reproduce: `python -X utf8 tools/constitution/history_1992.py --repo . --src <dir>`.\n',
        encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
