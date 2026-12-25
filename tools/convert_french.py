"""Make french/words.txt and french/french_phoneme_mapping from the French MFA dictionary (CC BY 4.0).

Usage: python tools/convert_french.py <french_mfa.dict>
The source is dictionary/french/mfa/v3.0.0 in https://github.com/MontrealCorpusTools/mfa-models.
Our own corrections are in french/corrections.txt, which this never touches.
"""
import re
import sys
import unicodedata
from pathlib import Path

# MFA phone -> (ASCII code used in the dictionary, xLights mouth shape)
PHONES = {
    'a': ('FR_A', 'AI'), 'ɑ': ('FR_A', 'AI'), 'ɑ̃': ('FR_AN', 'AI'),
    'e': ('FR_E', 'E'), 'ɛ': ('FR_EH', 'E'), 'i': ('FR_I', 'E'), 'ɛ̃': ('FR_IN', 'E'),
    'o': ('FR_O', 'O'), 'ɔ': ('FR_OH', 'O'), 'ɔ̃': ('FR_ON', 'O'), 'œ': ('FR_OE', 'O'),
    'ø': ('FR_EU', 'U'), 'ə': ('FR_SCHWA', 'U'), 'u': ('FR_OU', 'U'), 'y': ('FR_U', 'U'),
    'w': ('FR_W', 'WQ'), 'ɥ': ('FR_HU', 'WQ'),
    'p': ('FR_P', 'MBP'), 'b': ('FR_B', 'MBP'), 'm': ('FR_M', 'MBP'),
    'f': ('FR_F', 'FV'), 'v': ('FR_V', 'FV'), 'l': ('FR_L', 'L'),
    't': ('FR_T', 'etc'), 'd': ('FR_D', 'etc'), 'k': ('FR_K', 'etc'), 'c': ('FR_K', 'etc'),
    'ɡ': ('FR_G', 'etc'), 'ɟ': ('FR_G', 'etc'), 's': ('FR_S', 'etc'), 'z': ('FR_Z', 'etc'),
    'ʃ': ('FR_CH', 'etc'), 'ʒ': ('FR_J', 'etc'), 'n': ('FR_N', 'etc'), 'ɲ': ('FR_GN', 'etc'),
    'ŋ': ('FR_NG', 'etc'), 'ʁ': ('FR_R', 'etc'), 'j': ('FR_Y', 'etc'),
    'ts': ('FR_TS', 'etc'), 'tʃ': ('FR_TCH', 'etc'), 'dʒ': ('FR_DJ', 'etc'),
}
# l', d' and qu' go before any word starting with a vowel sound, the others only before verbs
ELISIONS = {"l'": 'l', "d'": 'd', "qu'": 'k'}
VERB_ELISIONS = {"j'": 'ʒ', "m'": 'm', "t'": 't', "s'": 's', "n'": 'n'}
SHORT_VERBS = set("ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais "
                  "aurait auraient eus eut es est étais était étions étiez étaient êtes en y irai iras ira irons irez "
                  "iront irais irait".split())
VERB_ENDINGS = set("e es ons ez ent ais ait ions iez aient ai as a âmes âtes èrent erai eras era erons erez eront erais "
                   "erait eraient ant é ée és ées er ir re is it issons issez issent issais issait issaient irai iras "
                   "ira irons irez iront s d t u us ue ues".split())
# where the shortest variant is not the usual one
PREFERRED = {'il': 'i l', 'ils': 'i l', 'monsieur': 'm ə s j ø', 'tous': 't u s', "puisqu'il": 'p ɥ i s k i l',
             "puisqu'ils": 'p ɥ i s k i l', "puisqu'on": 'p ɥ i s k ɔ̃', "puisqu'elle": 'p ɥ i s k ɛ l',
             "jusqu'au": 'ʒ y s k o', "jusqu'aux": 'ʒ y s k o', 'jusques': 'ʒ y s k ə',
             'ville': 'v i l', 'hier': 'j ɛ ʁ', 'petit': 'p ə t i', 'petits': 'p ə t i', 'super': 's y p ɛ ʁ', 'fils': 'f i s',
             'six': 's i s', 'dix': 'd i s', 'sept': 's ɛ t', 'huit': 'ɥ i t', 'neuf': 'n œ f', 'neufs': 'n œ f',
             'net': 'n ɛ t', 'but': 'b y t', 'bus': 'b y s', 'mat': 'm a t', 'chut': 'ʃ y t', 'soif': 's w a f',
             'ours': 'u ʁ s', 'mœurs': 'm œ ʁ s', 'hélas': 'e l a s', 'jadis': 'ʒ a d i s', 'christ': 'k ʁ i s t',
             'depuis': 'd ə p ɥ i', 'exact': 'ɛ ɡ z a k t', 'correct': 'k ɔ ʁ ɛ k t', 'yaourt': 'j a u ʁ t',
             'quasar': 'k a z a ʁ', 'scorbut': 's k ɔ ʁ b y t', 'oignons': 'ɔ ɲ ɔ̃', 'yeux': 'j ø', 'haïr': 'a i ʁ', 'jeans': 'dʒ i n',
             "c'est": 's ɛ', "c'était": 's e t ɛ', "c'étaient": 's e t ɛ', "qu'un": 'k ɛ̃', "qu'une": 'k y n'}
VOWEL_PHONES = set('a ɑ ɑ̃ e ɛ i ɛ̃ o ɔ ɔ̃ œ ø ə u y'.split())
VOWEL_LETTERS = set('aeiouyh')


def bare(s):
    s = s.replace('œ', 'oe').replace('æ', 'ae')
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))


def keys(w):
    return [w.upper()]


def spell_out(w, phones):
    # MFA writes l, m and n with a "y" colour as one phone before i and y: "lit" is ʎ i, "camion" k a mʲ ɔ̃.
    # ɲ is then either the gn of "ligne" or the n of "finir", which only the spelling tells apart.
    n_spellings = re.findall('gn|ñ|n(?=[iïîy])', w)
    if len(n_spellings) != phones.count('ɲ'):
        n_spellings = ['gn' if 'gn' in w or 'ñ' in w else 'n'] * phones.count('ɲ')
    out = []
    for i, p in enumerate(phones):
        base = {'ʎ': 'l', 'mʲ': 'm'}.get(p)
        after = phones[i + 1] if i + 1 < len(phones) else ''
        if p == 'ɲ' and n_spellings.pop(0) == 'n' and after:
            base = 'n'
        out.append(base or p)
        if base and after != 'i' and after in VOWEL_PHONES:
            out.append('j')
    return out


def everyday(w, variants):
    # MFA lists the variants alphabetically, not by use: the shortest is nearly always the everyday one
    if w.endswith('ent'):  # "content" the adjective, not the verb form of "conter"
        variants = [v for v in variants if v[-1] == 'ɑ̃'] or variants
    best = min(variants, key=len)
    for v in variants:  # songs keep the e of the first syllable: "petit", "cheveux"
        first = next((i for i, p in enumerate(v) if p in VOWEL_PHONES), 0)
        if v[first] == 'ə' and v[:first] + v[first + 1:] == best:
            return v
    return best


def read(path):
    words = {}
    for line in open(path, encoding='utf-8'):
        w, p = line.rstrip('\n').split('\t')
        phones = p.split()
        if 'spn' in phones or w[0] in '<[':
            continue
        words.setdefault(w, []).append(spell_out(w, phones))
    best = {w: everyday(w, v) for w, v in words.items()}
    best.update({w: p.split() for w, p in PREFERRED.items()})
    return best


def add_inflections(words):
    # regular forms MFA lacks that sound like a word it has
    added = {}
    for w, p in words.items():
        if len(w) > 3 and w.endswith('er') and p[-1] == 'e':
            for end in ('é', 'ée', 'és', 'ées', 'ez'):
                added.setdefault(w[:-2] + end, p)
            added.setdefault(w[:-2] + 'iez', p[:-1] + ['j', 'e'])
            added.setdefault(w[:-2] + 'ions', p[:-1] + ['j', 'ɔ̃'])
        if w.endswith('rire') and p[-1] == 'ʁ':
            added.setdefault(w[:-2] + 'ez', p[:-1] + ['j', 'e'])
            added.setdefault(w[:-2] + 'ons', p[:-1] + ['j', 'ɔ̃'])
    for w, p in list(words.items()) + list(added.items()):
        if len(w) > 3 and w[-1] not in "sxz'" and w[-2:] not in ('er', 'ir', 're', 'nt'):
            added.setdefault(w + 's', p)
    new = {w: p for w, p in added.items() if w not in words}
    words.update(new)
    return len(new)


def main(src, out):
    words = read(src)
    unknown = {p for ps in words.values() for p in ps} - set(PHONES)
    if unknown:
        sys.exit(f'phones without a mouth shape: {unknown}')
    inflected = add_inflections(words)
    words['fier'] = 'f j ɛ ʁ'.split()  # the adjective; its forms above come from the verb
    entries = {}
    for w, p in words.items():  # MFA reads the plain "oe" spelling letter by letter
        if 'œ' in w:
            entries[str.upper(w.replace('œ', 'oe'))] = p
    for w, p in words.items():
        for k in keys(w):
            entries.setdefault(k, p)
    direct = len(entries)
    stems = {w[:-2] for w in words if w[-2:] in ('er', 'ir', 're') and len(w) > 4}
    verbs = SHORT_VERBS | {w for w in words if w + 're' in words} | {w for w in words for n in range(1, 7) if w[-n:] in VERB_ENDINGS and w[:-n] in stems}
    for w, p in words.items():
        glide = p[0] in ('w', 'ɥ', 'j')
        if "'" in w or bare(w)[0] not in VOWEL_LETTERS or not (p[0] in VOWEL_PHONES or glide):
            continue
        for prefix, phone in (ELISIONS | (VERB_ELISIONS if w in verbs else {})).items():
            for k in list(keys(prefix + w))[:3]:
                entries.setdefault(k, [phone] + p)
    elided = len(entries)
    for w, p in words.items():  # words typed without their accents, when not another word
        entries.setdefault(bare(w).upper(), p)
    with open(out / 'words.txt', 'w', encoding='utf-8', newline='\n') as f:
        for k in sorted(entries):
            f.write(k + '  ' + ' '.join(PHONES[p][0] for p in entries[k]) + '\n')
    with open(out / 'french_phoneme_mapping', 'w', encoding='utf-8', newline='\n') as f:
        f.write('# Mouth shape for each French sound code used in french_dictionary\n')
        for code, mouth in dict(sorted(PHONES.values())).items():
            f.write(f'{code} {mouth}\n')
    print(f'{len(words)} words ({inflected} inflected) -> {direct} spellings, +{elided - direct} elided, '
          f'+{len(entries) - elided} without accents = {len(entries)} entries')


main(sys.argv[1], Path(__file__).resolve().parent.parent / 'french')
