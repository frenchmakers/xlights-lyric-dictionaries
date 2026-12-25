# Lyric dictionaries for xLights

🇫🇷 [Version française plus bas](#dictionnaires-de-paroles-pour-xlights)

[xLights](https://xlights.org) breaks the words of a song down into mouth shapes for singing faces. It comes with an
English dictionary. This repository has the files that add other languages. It is a community project, not part of xLights.

| Language | Words | Source | Licence |
|---|---|---|---|
| French | about 395,000 | [French MFA dictionary v3.0.0](https://github.com/MontrealCorpusTools/mfa-models/tree/main/dictionary/french/mfa/v3.0.0) | [CC BY 4.0](french/LICENSE) |

## Install

You need a version of xLights newer than 2026.23.

1. Download the ZIP of your language from the [latest release](../../releases/latest).
2. In your show folder, make a folder named `dictionaries` and unzip the files into it. A media folder works too.
3. In the sequencer, right-click the timing track with your lyrics, choose *Breakdown Phrases*, then *Breakdown Words*. The menu now offers
   *Automatic*, *English* and your language. *Automatic* finds the language of each phrase, so a song can mix them.

To update, replace the files with the new ones.

## A word is missing or wrong

- **For you, right now:** add it in xLights with *Tools > User Lyric Dictionary*. Your own words always come first.
- **For everyone:** [open an issue](../../issues/new/choose) with the word and how it is pronounced. Please give only the
  words, not the lyrics of a song.

You can also send a pull request that adds the word to `corrections.txt`, in the folder of the language:

```
BONJOUR  FR_B FR_ON FR_J FR_OU FR_R
```

Don't edit `words.txt`: it is generated from the source dictionary.

### French sounds

| Vowels | | Consonants | |
|---|---|---|---|
| `FR_A` | p**a**tte | `FR_B` `FR_D` `FR_F` `FR_G` `FR_K` `FR_L` | **b**on, **d**oux, **f**eu, **g**are, **c**afé, **l**it |
| `FR_AN` | bl**an**c | `FR_M` `FR_N` `FR_P` `FR_R` `FR_S` `FR_T` | **m**ain, **n**eige, **p**orte, **r**ouge, **s**oleil, **t**emps |
| `FR_E` | **é**t**é** | `FR_V` `FR_Z` | **v**in, ro**s**e |
| `FR_EH` | m**è**re | `FR_CH` | **ch**at |
| `FR_EU` | f**eu** | `FR_J` | **j**our |
| `FR_I` | l**i**t | `FR_GN` | monta**gn**e |
| `FR_IN` | v**in** | `FR_NG` | parki**ng** |
| `FR_O` | m**o**t | `FR_Y` | f**ill**e |
| `FR_OE` | c**œu**r | `FR_W` | **ou**i |
| `FR_OH` | p**o**rte | `FR_HU` | h**u**it |
| `FR_ON` | b**on** | `FR_TS` | **ts**ar |
| `FR_OU` | l**ou**p | `FR_TCH` | ma**tch** |
| `FR_SCHWA` | d**e**main | `FR_DJ` | **j**eans |
| `FR_U` | l**u**ne | | |

## A new language

[Open an issue](../../issues/new/choose). Two things are needed: a pronunciation dictionary with a licence that allows
sharing it, and someone who speaks the language to check the result on a song. A language is not published without that check.

## Make the ZIP files

`python tools/build.py` checks every word and writes one ZIP per language in `dist/` (Python 3, nothing to install).
`tools/convert_french.py` makes `french/words.txt` from the source dictionary.

---

# Dictionnaires de paroles pour xLights

[xLights](https://xlights.org) découpe les mots d'une chanson en formes de bouche pour les visages chantants. Il est fourni
avec un dictionnaire anglais. Ce dépôt contient les fichiers qui ajoutent d'autres langues. C'est un projet de la
communauté, il ne fait pas partie d'xLights.

## Installer

Il faut une version d'xLights plus récente que la 2026.23.

1. Téléchargez le ZIP de votre langue dans la [dernière version](../../releases/latest).
2. Dans votre dossier de show, créez un dossier nommé `dictionaries` et décompressez-y les fichiers. Un dossier de médias
   convient aussi.
3. Dans le séquenceur, faites un clic droit sur la piste de temps qui contient vos paroles et choisissez
   *Breakdown Phrases*, puis *Breakdown Words*. Le menu propose maintenant *Automatic*, *English* et votre langue. *Automatic* trouve la langue de
   chaque phrase : une chanson peut donc en mélanger plusieurs.

Pour mettre à jour, remplacez les fichiers par les nouveaux.

## Un mot manque ou est faux

- **Pour vous, tout de suite :** ajoutez-le dans xLights avec *Tools > User Lyric Dictionary*. Vos propres mots passent
  toujours en premier.
- **Pour tout le monde :** [ouvrez un ticket](../../issues/new/choose) avec le mot et sa prononciation. Donnez seulement les
  mots, pas les paroles de la chanson.

Vous pouvez aussi proposer une modification qui ajoute le mot dans `corrections.txt`, dans le dossier de la langue. Les sons
français sont dans le [tableau plus haut](#french-sounds). Ne modifiez pas `words.txt` : il est généré.

## Une nouvelle langue

[Ouvrez un ticket](../../issues/new/choose). Il faut deux choses : un dictionnaire de prononciation dont la licence permet le
partage, et une personne qui parle la langue pour vérifier le résultat sur une chanson. Sans cette vérification, une langue
n'est pas publiée.

---

## Licence

Everything here is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and so is what you contribute. You can
reuse and change it, also commercially, if you credit both sources and say what you changed. For French:

> French lyric dictionary for xLights, by FrenchMakers and contributors
> (https://github.com/frenchmakers/xlights-lyric-dictionaries), adapted from the French MFA dictionary v3.0.0 by Michael
> McAuliffe and Morgan Sonderegger (https://github.com/MontrealCorpusTools/mfa-models). CC BY 4.0.

What we changed: one pronunciation per word, sounds renamed, elided and inflected forms added, errors corrected.

🇫🇷 Vous pouvez réutiliser et modifier ces fichiers, même dans un produit commercial, à condition de citer les deux sources
ci-dessus et d'indiquer vos changements.
