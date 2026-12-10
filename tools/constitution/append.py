"""Brings the Belize Constitution in cap/4/ up to date: the two Acts that have amended it since the Revised Edition
2020, applied one commit per Act on top of main (append-only), then a commit adding cap/4/README.md and this script.

    python -X utf8 tools/constitution/append.py --repo DIR [--src DIR] [--offline] [--dry-run --out DIR]
                                                [--now 2026-12-10T12:00:00Z] [--branch main]

cap/4/ holds Chapter 4 of the Substantive Laws of Belize, Revised Edition 2020, as at 31 December 2020 (commit
896b412). The Attorney General's Ministry publishes no later consolidation. Since then:

1. Belize Constitution (Ninth Amendment) Act, 2021 (No. 6 of 2021), assented 6 May 2021: s. 98(2), (3), (4), (8)
   and s. 102(2), (3), (7) replaced, s. 102(1A) and (1B) inserted, s. 110G inserted after s. 110F.
2. Belize Constitution (Tenth Amendment) Act, 2022 (No. 25 of 2022), assented 7 November 2022: "Supreme Court"
   becomes "High Court" wherever it appears; s. 94 replaced (the Senior Courts); s. 95(2), 100(2) and 110F(2)
   replaced; "President" becomes "Chief Justice" in s. 100(4) and s. 100(5) is inserted; in s. 131(1) the definition
   of "Supreme Court" is deleted and one of "High Court" inserted.

Neither Act sets a commencement day, so each came into force on assent (Interpretation Act, Cap. 1, s. 41). The
operations of each Act are written out below (ACTS) from its text; the wording they put in is the Act's. Each file an
Act changes gets the Act's citation on its "- Margin notes:" line, as the Revised Edition cites amending Acts.

What it does:
- downloads the Act PDFs from agm.gov.bz into --src (--offline: reads them there) and checks their sha256;
- if pdftotext (poppler) is on PATH, checks that every passage it puts in appears in its Act's text (letters and
  digits compared); without it this check is skipped with a notice;
- reads cap/4/ from the tip of --branch, applies each Act in turn, builds each tree with a temporary index (no
  checkout) and commits it: author the Act (<act-YYYY-N@agm-gov-bz.invalid>, as the Act's own commit in acts/),
  dated noon America/Belize (UTC-6) on the in-force day; committer Lexifina, dated --now (default: the current time;
  never earlier than the tip's committer date); then moves --branch to the last commit. Pushing is left to the user.
- --dry-run --out DIR writes the final cap/4/ files to DIR and commits nothing.

It refuses to run if cap/4/110G.md already exists on the branch (already applied). To rebuild the published
commits, run it on a branch at 43dfad3 (the commit before them) with the same --now and --retrieved:
    git branch rebuild 43dfad3
    python -X utf8 tools/constitution/append.py --repo . --branch rebuild --now <committer date> --retrieved <day>
Standard library only.
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.request
from pathlib import Path

LAW = 'cap/4'
COMMITTER = ('Lexifina', 'belize-law@lexifina.com')
TZ = '-06:00'  # America/Belize, no daylight saving
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
AGM = 'https://agm.gov.bz/uploads/laws/'
REVISED = {
    'url': AGM + '6aa0784753c95_CAP_04_Belize_Constitution_Act.pdf',
    'sha256': 'c70083f541496d955cf07d52a9e60dd21dea81821a95974cd66253db4434573c',
}

REMOVAL_GROUNDS = [
    '(a) inability to perform the functions of his office (whether arising from infirmity of body or mind or from any '
    'other cause);',
    '(b) persistently failing to give written decisions and reasons for the decision;',
]
QUESTION = ('removed from office if the question of his removal from office for inability to perform the functions of '
            'his office, for persistently not writing decisions, for failing to give decisions and reasons for the '
            'decisions within such time as may be prescribed by the National Assembly or for misbehaviour, has been '
            'referred to the Judicial and Legal Services Commission in writing and the Judicial and Legal Services '
            'Commission, after considering the matter, recommends in writing to the Belize Advisory Council that the '
            'question of removal ought to be investigated.')
POWER = ('from office for inability to perform the functions of his office, for persistently not writing decisions, '
         'for failing to give decisions and reasons for the decisions within such time as may be prescribed by the '
         'National Assembly or for misbehaviour, vests in the Governor-General, acting in accordance with this section.')

ACTS = [
    {
        'act': 'No. 6 of 2021', 'cite': '6 of 2021', 'email': 'act-2021-6@agm-gov-bz.invalid',
        'title': 'BELIZE CONSTITUTION (NINTH AMENDMENT) ACT, 2021',
        'name': 'Belize Constitution (Ninth Amendment) Act, 2021',
        'in_force': '2021-05-06', 'assented': '2021-05-06', 'gazetted': '2021-05-08',
        'url': AGM + '639771269b90f_Act_No-06-of-2021-Belize-constitution-ninth-amendment-act-2021.pdf',
        'sha256': 'e96251c31856294b757f8bcea6c201e70a1a5d762ab8829b4cd1474edadac03d',
        'summary': ('section 98(2), (3), (4) and (8) and section 102(2), (3) and (7) replaced, section 102(1A) and '
                    '(1B) inserted, and a new section 110G after section 110F: a judge may also be removed for '
                    'persistently failing to give written decisions and reasons, or to give them within the time the '
                    'National Assembly prescribes, and the Judicial and Legal Services Commission may extend that '
                    'time; a judge past his age or term may finish part-heard cases for the period his instrument '
                    'of appointment states'),
        'ops': [
            ('replace_sub', '98', '2', [
                '(2) Notwithstanding that he has attained the age at which he is required by or under this section to '
                'vacate his office, a person holding the office of a justice of the Supreme Court may be permitted to '
                'continue in office for so long after attaining that age as may be necessary to enable him to deliver '
                'judgment or to do any other thing in relation to proceedings that were commenced before him before '
                'he attained that age only for such period as may be stated in an instrument of appointment.']),
            ('replace_sub', '98', '3', [
                '(3) A justice of the Supreme Court may be removed from office for–', *REMOVAL_GROUNDS,
                '(c) persistently failing to give written decisions and reasons for the decisions within such time as '
                'may be prescribed by the National Assembly; or',
                '(d) misbehaviour.']),
            ('replace_sub', '98', '4', ['(4) A justice of the Supreme Court may be ' + QUESTION]),
            ('replace_sub', '98', '8', ['(8) The power to remove a justice of the Supreme Court ' + POWER]),
            ('insert_after_sub', '102', '1', [
                '(1A) Notwithstanding the expiration of the period of appointment of a Justice of Appeal to that office '
                'or upon his resignation, a person holding the office of a Justice of Appeal may be permitted to '
                'continue in office for so long after the expiration of the period of appointment or his resignation '
                'as may be necessary to enable him to deliver judgment or to do any other thing in relation to '
                'proceedings that were commenced before the expiration of the period of appointment or his '
                'resignation.',
                '(1B) A Justice of Appeal permitted to continue in office under sub-section (1A) shall continue only '
                'for such period as stated in an instrument of appointment.']),
            ('replace_sub', '102', '2', [
                '(2) A Justice of the Court of Appeal may be removed from office for–', *REMOVAL_GROUNDS,
                '(c) persistently failing to give decisions and reasons for the decisions within such time as may be '
                'prescribed by the National Assembly; or',
                '(d) misbehaviour.']),
            ('replace_sub', '102', '3', ['(3) A Justice of the Court of Appeal may be ' + QUESTION]),
            ('replace_sub', '102', '7', ['(7) The power to remove a Justice of the Court of Appeal ' + POWER]),
            ('new_section', '110G', 'Power to extend time to give a decision and reasons for a decision.', [
                'The Judicial and Legal Services Commission shall have the power to extend the time prescribed by the '
                'National Assembly for the Supreme Court or the Court of Appeal, as the case may be, to give a written '
                'decision and reasons for the decision.'], '110F'),
        ],
    },
    {
        'act': 'No. 25 of 2022', 'cite': '25 of 2022', 'email': 'act-2022-25@agm-gov-bz.invalid',
        'title': 'BELIZE CONSTITUTION (TENTH AMENDMENT) ACT, 2022',
        'name': 'Belize Constitution (Tenth Amendment) Act, 2022',
        'in_force': '2022-11-07', 'assented': '2022-11-07', 'gazetted': '2022-11-12',
        'url': AGM + '639771ad868b4_Act_No._25_of_2022_Belize_Constitution_Tenth_Amendment_Act___2022.pdf',
        'sha256': 'f28c569735caff2c7dabeb85682e4356bde0d3642358ab39a4e40573fadee828',
        'summary': ('the term "Supreme Court" is replaced by "High Court" wherever it appears (headings included, and '
                    'the "former Supreme Court" of section 139); section 94 is replaced: the Senior Courts, the Court '
                    'of Appeal and the High Court of Justice, with the Chief Justice as head of the Senior Courts and '
                    'of the Judiciary; section 95(2) (two Senior High Court Justices), 100(2) (the Chief Justice a '
                    'Justice of Appeal) and 110F(2) (the judicial and legal services; its proviso goes with it) are '
                    'replaced; in 100(4) the Chief Justice, not the President, appoints where the Court of Appeal '
                    'sits, and a new 100(5) gives the President the administrative functions the Chief Justice '
                    'assigns; in section 131(1) the definition of "Supreme Court" gives way to one of "High Court"'),
        'ops': [
            ('delete_line', '131', '“Supreme Court” means'),
            ('replace_section', '94', 'Establishment of Senior Courts.', [
                '(1) There shall be for Belize the Senior Courts which shall be senior courts of record.',
                '(2) The Senior Courts shall consist of the Court of Appeal and the High Court of Justice.',
                '(3) The Chief Justice shall be the head of the Senior Courts and head of the Judiciary.']),
            ('replace_sub', '95', '2', [
                '(2) The Justices of the High Court shall be the Chief Justice, two Senior High Court Justices and such '
                'number of other justices as may from time to time be prescribed by the National Assembly,',
                'Provided that the office of a justice shall not be abolished while there is a substantive holder '
                'thereof.']),
            ('replace_sub', '100', '2', [
                '(2) The Justices of the Court of Appeal shall be–',
                '(a) the Chief Justice, by virtue of his office as head of the Senior Courts and head of the '
                'Judiciary;',
                '(b) a President; and',
                '(c) such number of other Justices as may be prescribed by the National Assembly,',
                'Provided that the office of Justice of Appeal shall not be abolished while there is a substantive '
                'holder of that office.']),
            ('replace_in_sub', '100', '4', 'President', 'Chief Justice'),
            ('insert_after_sub', '100', '4', [
                '(5) The President shall be responsible for such administrative functions of the Court of Appeal as '
                'assigned in writing by the Chief Justice.']),
            ('replace_sub', '110F', '2', [
                '(2) In this section, “judicial and legal services” means service as Registrar General, Deputy '
                'Registrar General, Chief Registrar and Deputy Registrar of the Court of Appeal, Master of the High '
                'Court, Registrar and Deputy Registrar of the High Court, Chief Magistrate, Magistrate, Legal '
                'Draftsman, Law Revision Counsel, Parliamentary Counsel, Senior Crown Counsel, Crown Counsel, '
                'Registrar and Deputy Registrar of Intellectual Property, Assistant Registrar, Companies and '
                'Corporate Affairs Registry, and such other posts requiring a legal qualification as the '
                'Governor-General, acting in accordance with the advice of the Prime Minister, may from time to time '
                'by Order published in the Gazette, prescribe.']),
            ('substitute_all', 'Supreme Court', 'High Court'),
            ('insert_line_before', '131', '“the House” means',
             '“High Court” means the High Court of Justice established by this Constitution;'),
        ],
    },
]

SUB = re.compile(r'\((\d+[A-Z]?)\) ')
FURNITURE = re.compile(r'^(\d+|Belize Constitution|\[No\. \d+|No\. \d+\]|(Amendment of|Insertion of|Repeal and '
                       r'replacement of)( section [0-9A-Z]+\.)?|section [0-9A-Z]+\.)$')


def die(msg):
    sys.exit('append.py: ' + msg)


def git(repo, *args, env=None, data=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(['git', '-C', str(repo), *args], input=data, capture_output=True, env=e)
    if r.returncode:
        die('git %s: %s' % (' '.join(args[:2]), r.stderr.decode('utf-8', 'replace').strip()))
    return r.stdout


def fetch(url, sha, src, offline):
    path = Path(src) / url.rsplit('/', 1)[1]
    if not path.exists():
        if offline:
            die('missing %s (run without --offline to download it)' % path)
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != sha:
        die('%s: sha256 %s, expected %s' % (path.name, got, sha))
    return path


def letters(s):
    s = unicodedata.normalize('NFKC', s).lower()
    return re.sub(r'[^a-z0-9]', '', s)


def check_wording(act, pdf):
    """Every passage the Act puts in must appear in the Act's own text."""
    if not shutil.which('pdftotext'):
        print('  pdftotext not found: wording of %s not checked against its PDF' % act['act'])
        return
    raw = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True,
                         check=True).stdout.decode('utf-8', 'replace')
    # drop the page furniture a page break puts inside a passage: page numbers, the running head, margin notes
    text = letters(' '.join(ln for ln in raw.splitlines() if not FURNITURE.match(ln.strip())))
    passages = []
    for op in act['ops']:
        if op[0] in ('replace_sub', 'insert_after_sub'):
            passages += op[3]
        elif op[0] in ('new_section', 'replace_section'):
            passages += [op[2], *op[3]]
        elif op[0] == 'insert_line_before':
            passages.append(op[3].rstrip(';'))
    missing = [p for p in passages if letters(p) not in text]
    if missing:
        die('%s: not in the Act text: %s' % (act['act'], missing))
    print('  %s: %d passages found in the Act text' % (act['act'], len(passages)))


def block(lines, label):
    """[start, end) of subsection `label`: from its "(label) " line to the next subsection or the margin notes."""
    starts = [i for i, ln in enumerate(lines) if ln.startswith('(%s) ' % label)]
    if len(starts) != 1:
        die('subsection (%s) found %d times' % (label, len(starts)))
    i = starts[0]
    j = i + 1
    while j < len(lines) and not SUB.match(lines[j]) and not lines[j].startswith('- Margin notes:'):
        j += 1
    return i, j


def apply(files, index, act):
    changed = set()

    def get(sec):
        name = sec + '.md'
        if name not in files:
            die('%s: no file %s' % (act['act'], name))
        changed.add(name)
        return files[name].rstrip('\n').split('\n')

    def put(sec, lines):
        files[sec + '.md'] = '\n'.join(lines) + '\n'

    for op in act['ops']:
        kind = op[0]
        if kind == 'replace_sub':
            _, sec, label, new = op
            lines = get(sec)
            i, j = block(lines, label)
            lines[i:j] = new
            put(sec, lines)
        elif kind == 'insert_after_sub':
            _, sec, label, new = op
            lines = get(sec)
            _, j = block(lines, label)
            if any(ln.startswith(new[0].split(' ')[0] + ' ') for ln in lines):
                die('%s: %s already present' % (sec, new[0][:6]))
            lines[j:j] = new
            put(sec, lines)
        elif kind == 'replace_in_sub':
            _, sec, label, old, new = op
            lines = get(sec)
            i, j = block(lines, label)
            hits = sum(ln.count(old) for ln in lines[i:j])
            if hits != 1:
                die('%s(%s): "%s" found %d times' % (sec, label, old, hits))
            lines[i:j] = [ln.replace(old, new) for ln in lines[i:j]]
            put(sec, lines)
        elif kind == 'new_section':
            _, sec, heading, body, after = op
            name = sec + '.md'
            if name in files:
                die('%s already exists' % name)
            files[name] = '\n'.join(['# %s. %s' % (sec, heading), *body]) + '\n'
            changed.add(name)
            index.insert(index.index(after + '.md') + 1, name)
        elif kind == 'replace_section':
            _, sec, heading, body = op
            lines = get(sec)
            notes = [ln for ln in lines if ln.startswith('- Margin notes:')]
            put(sec, ['# %s. %s' % (sec, heading), *body, *notes])
        elif kind == 'delete_line':
            _, sec, prefix = op
            lines = get(sec)
            keep = [ln for ln in lines if not ln.startswith(prefix)]
            if len(keep) != len(lines) - 1:
                die('%s: "%s" line found %d times' % (sec, prefix, len(lines) - len(keep)))
            put(sec, keep)
        elif kind == 'insert_line_before':
            _, sec, anchor, new = op
            lines = get(sec)
            hits = [i for i, ln in enumerate(lines) if anchor in ln]
            if len(hits) != 1:
                die('%s: "%s" found on %d lines' % (sec, anchor, len(hits)))
            i = hits[0]
            head, _, tail = lines[i].partition(anchor)
            if head.strip():  # the anchor is mid-line: start it on its own line
                lines[i:i + 1] = [head.rstrip(), new, anchor + tail]
            else:
                lines[i:i] = [new]
            put(sec, lines)
        elif kind == 'substitute_all':
            _, old, new = op
            n = 0
            for name in list(files):
                if old in files[name]:
                    n += files[name].count(old)
                    files[name] = files[name].replace(old, new)
                    changed.add(name)
            print('  "%s" -> "%s": %d replacements' % (old, new, n))
            if not n:
                die('no "%s" to replace' % old)
        else:
            die('unknown operation ' + kind)

    for name in sorted(changed):  # cite the Act in the margin notes
        lines = files[name].rstrip('\n').split('\n')
        if lines[-1].startswith('- Margin notes:'):
            lines[-1] = lines[-1].rstrip().rstrip('.') + '; %s.' % act['cite']
        else:
            lines.append('- Margin notes: %s.' % act['cite'])
        files[name] = '\n'.join(lines) + '\n'
    return changed


def long_date(day):
    d = dt.date.fromisoformat(day)
    return '%d %s %d' % (d.day, d.strftime('%B'), d.year)


def message(act):
    return '\n'.join([
        'Chapter 4, Belize Constitution Act: as amended by Act No. %s, %s, in force %s'
        % (act['act'][4:], act['title'], long_date(act['in_force'])),
        '',
        'The text of Chapter 4 of the Substantive Laws of Belize as the Revised Edition 2020 has it, with the '
        'amendments made by the %s (Act %s) put in as the Act directs: %s.' % (act['name'], act['act'],
                                                                            act['summary']),
        'The wording put in is the Act\'s, from the Attorney General\'s Ministry\'s PDF of the Act (also in '
        'acts/%s/ in this repository). The Act sets no commencement day, so it came into force on %s, the day '
        'the Governor-General assented to it (Interpretation Act, Cap. 1, s. 41). The margin notes of each file it '
        'changes cite %s.' % ('/'.join(reversed(act['cite'].split(' of '))), long_date(act['assented']),
                              act['cite']),
        '',
        'Kind: constitution',
        'In-force: %s' % act['in_force'],
        'In-force-basis: assent',
        'Assented: %s' % act['assented'],
        'Gazetted: %s' % act['gazetted'],
        'Law: Belize Constitution Act',
        'Chapter: 4',
        'Amended-by: Act %s' % act['act'],
        'Source: %s' % act['url'],
        '',
    ])


def readme(acts, retrieved, index):
    rows = ['| Revised Edition 2020, as at 31 December 2020 | 2020-12-31 (as-at date) | %s |' % REVISED['url']]
    rows += ['| %s (Act %s) | %s (assent) | %s |' % (a['name'], a['act'], a['in_force'], a['url']) for a in acts]
    shas = ['- `%s`: `%s`' % (x['url'].rsplit('/', 1)[1], x['sha256']) for x in [REVISED, *acts]]
    return '\n'.join([
        '# Belize Constitution (Chapter 4)',
        '',
        'The Belize Constitution Act, Chapter 4 of the Substantive Laws of Belize, as in force on %s: the '
        'Revised Edition 2020 text with the two Acts that have amended it since applied, one commit each. '
        'One file per section or schedule, and the title (%d files, in the order of `index.txt`).'
        % (long_date(retrieved), len(index)),
        '',
        '| Version | In force | Official text (Attorney General\'s Ministry) |',
        '| --- | --- | --- |',
        *rows,
        '',
        'Neither Act sets a commencement day, so each came into force on assent (Interpretation Act, Cap. 1, '
        's. 41). The amended files are the Revised Edition text with each Act\'s wording put in as the Act directs; '
        'each file an Act changes cites it on its "Margin notes" line. Section 110G is new. The Tenth Amendment '
        'replaces "Supreme Court" with "High Court" wherever it appears, so section 139 now speaks of the '
        '"former High Court".',
        '',
        'No later Act amending the Constitution is in the Ministry\'s list of Acts (to Act No. 23 of 2026). '
        'Retrieved %s; sha256 of the source files:' % retrieved,
        '',
        *shas,
        '',
        'Rebuild with `python -X utf8 tools/constitution/append.py --repo .` (see its docstring).',
        '',
    ])


def make_tree(repo, parent, files, extra, env_index):
    git(repo, 'read-tree', parent, env=env_index)
    for path, text in sorted({**{'%s/%s' % (LAW, n): t for n, t in files.items()}, **extra}.items()):
        data = text if isinstance(text, bytes) else text.encode('utf-8')
        sha = git(repo, 'hash-object', '-w', '--stdin', data=data).decode().strip()
        git(repo, 'update-index', '--add', '--cacheinfo', '100644,%s,%s' % (sha, path), env=env_index)
    return git(repo, 'write-tree', env=env_index).decode().strip()


def commit(repo, tree, parent, msg, author, adate, cdate):
    env = {'GIT_AUTHOR_NAME': author[0], 'GIT_AUTHOR_EMAIL': author[1], 'GIT_AUTHOR_DATE': adate,
           'GIT_COMMITTER_NAME': COMMITTER[0], 'GIT_COMMITTER_EMAIL': COMMITTER[1], 'GIT_COMMITTER_DATE': cdate}
    return git(repo, '-c', 'user.name=%s' % COMMITTER[0], '-c', 'user.email=%s' % COMMITTER[1], 'commit-tree',
               tree, '-p', parent, env=env, data=msg.encode('utf-8')).decode().strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', required=True)
    ap.add_argument('--src', default=None, help='where the PDFs are kept (default: a temporary folder)')
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--branch', default='main')
    ap.add_argument('--now', default=None, help='committer date, e.g. 2026-12-10T12:00:00Z')
    ap.add_argument('--retrieved', default=None, help='retrieval date for the README (default: today)')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    src = Path(a.src) if a.src else Path(tempfile.mkdtemp(prefix='belize-constitution-'))
    src.mkdir(parents=True, exist_ok=True)

    tip = git(repo, 'rev-parse', 'refs/heads/' + a.branch).decode().strip()
    names = git(repo, 'ls-tree', '--name-only', tip, LAW + '/').decode('utf-8').split()
    if LAW + '/110G.md' in names:
        die('cap/4/110G.md is already on %s: nothing to do' % a.branch)
    files = {p.rsplit('/', 1)[1]: git(repo, 'cat-file', 'blob', '%s:%s' % (tip, p)).decode('utf-8')
             for p in names if p.endswith('.md')}
    index = git(repo, 'cat-file', 'blob', '%s:%s/index.txt' % (tip, LAW)).decode().split()
    if sorted(index) != sorted(files):
        die('index.txt does not list the .md files of cap/4/')

    fetch(REVISED['url'], REVISED['sha256'], src, a.offline)
    for act in ACTS:
        check_wording(act, fetch(act['url'], act['sha256'], src, a.offline))

    now = a.now or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    tip_cdate = git(repo, 'log', '-1', '--format=%cI', tip).decode().strip()
    if dt.datetime.fromisoformat(now.replace('Z', '+00:00')) < dt.datetime.fromisoformat(tip_cdate):
        die('--now %s is earlier than the tip\'s committer date %s' % (now, tip_cdate))
    retrieved = a.retrieved or now[:10]

    fd, tmp_index = tempfile.mkstemp(prefix='belize-index-')
    os.close(fd)
    env_index = {'GIT_INDEX_FILE': tmp_index}
    parent = tip
    try:
        for act in ACTS:
            changed = apply(files, index, act)
            print('  %s: %d files changed' % (act['act'], len(changed)))
            if a.dry_run:
                continue
            tree = make_tree(repo, parent, files, {'%s/index.txt' % LAW: '\n'.join(index) + '\n'}, env_index)
            author = ('%s (%s)' % (act['title'], act['act']), act['email'])
            parent = commit(repo, tree, parent, message(act), author, act['in_force'] + 'T12:00:00' + TZ, now)
            print('  commit %s %s' % (parent, act['act']))
        text = readme(ACTS, retrieved, index)
        if a.dry_run:
            out = Path(a.out or 'out')
            out.mkdir(parents=True, exist_ok=True)
            for n, t in files.items():
                (out / n).write_text(t, encoding='utf-8', newline='\n')
            (out / 'index.txt').write_text('\n'.join(index) + '\n', encoding='utf-8', newline='\n')
            (out / 'README.md').write_text(text, encoding='utf-8', newline='\n')
            print('  dry run: %d files written to %s' % (len(files) + 2, out))
            return
        tree = make_tree(repo, parent, {}, {'%s/README.md' % LAW: text,
                                            'tools/constitution/append.py': Path(__file__).read_bytes()}, env_index)
        msg = ('Chapter 4, Belize Constitution Act: cap/4/README.md (versions, sources, sha256) and '
               'tools/constitution/append.py, which rebuilds the two amendment commits\n')
        parent = commit(repo, tree, parent, msg, COMMITTER, now, now)
        print('  commit %s README and tool' % parent)
        git(repo, 'update-ref', 'refs/heads/' + a.branch, parent, tip)
        print('%s -> %s' % (a.branch, parent))
    finally:
        os.unlink(tmp_index)


if __name__ == '__main__':
    main()
