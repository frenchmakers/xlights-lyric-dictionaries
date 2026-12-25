"""Check the dictionaries and make one ZIP per language in dist/.

Usage: python tools/build.py            all languages
       python tools/build.py french     one language

A language is a folder with:
  header.txt                  comment lines that go first in the dictionary (## name:, ## code:, ## common:, credit)
  words.txt                   WORD SOUND SOUND ...
  corrections.txt             same format, wins over words.txt
  <folder>_phoneme_mapping    SOUND MOUTH
  LICENSE                     licence of the word list
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOUTHS = {'AI', 'E', 'O', 'U', 'WQ', 'L', 'MBP', 'FV', 'etc'}


def lines(path):
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        fields = line.split()
        if fields and not line.startswith('#'):
            yield number, fields


def build(folder):
    errors = []
    mapping = folder / f'{folder.name}_phoneme_mapping'
    sounds = {}
    for number, fields in lines(mapping):
        if len(fields) != 2 or fields[1] not in MOUTHS:
            errors.append(f'{mapping.name}:{number}: expected SOUND MOUTH, with a mouth among {" ".join(sorted(MOUTHS))}')
        else:
            sounds[fields[0]] = fields[1]

    words = {}
    for name in ('words.txt', 'corrections.txt'):
        seen = {}
        for number, (word, *pronunciation) in lines(folder / name):
            word = word.upper().replace('\u2019', "'")
            unknown = [s for s in pronunciation if s not in sounds]
            if not pronunciation:
                errors.append(f'{name}:{number}: {word} has no sounds')
            if unknown:
                errors.append(f'{name}:{number}: {word} uses unknown sounds: {" ".join(unknown)}')
            if word in seen:
                errors.append(f'{name}:{number}: {word} is already on line {seen[word]}')
            seen[word] = number
            words[word] = pronunciation

    header = (folder / 'header.txt').read_text(encoding='utf-8').splitlines()
    for field in ('name', 'code', 'common'):
        if not any(line.startswith(f'## {field}:') for line in header):
            errors.append(f'header.txt: no "## {field}:" line')
    if any(not line.startswith('##') for line in header):
        errors.append('header.txt: every line must start with ##')
    if errors:
        print(f'{folder.name}: {len(errors)} error(s)')
        for error in errors[:50]:
            print(f'  {folder.name}/{error}')
        return False

    text = '\n'.join(header + [f'{word}  {" ".join(words[word])}' for word in sorted(words)]) + '\n'
    out = ROOT / 'dist' / f'{folder.name}.zip'
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, content in ((f'{folder.name}_dictionary', text),
                              (mapping.name, mapping.read_text(encoding='utf-8')),
                              (f'{folder.name}_LICENSE.txt', (folder / 'LICENSE').read_text(encoding='utf-8'))):
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), content, zipfile.ZIP_DEFLATED, 9)
    print(f'{folder.name}: {len(words)} words, {len(sounds)} sounds -> dist/{out.name} ({out.stat().st_size / 1e6:.1f} MB)')
    return True


def main():
    folders = [ROOT / name for name in sys.argv[1:]] or sorted(p.parent for p in ROOT.glob('*/words.txt'))
    results = [build(folder) for folder in folders]
    sys.exit(0 if results and all(results) else 1)


main()
