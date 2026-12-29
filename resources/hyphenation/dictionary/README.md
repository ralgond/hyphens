# Gecko hyphenation dictionaries (staging area)

Source: `github.com/mozilla/gecko-dev` (mozilla-central mirror),
`intl/locales/<lang>/hyphenation/`.
Downloaded 2026-12-28. 46 languages, ~2.8MB total, all declared `UTF-8`.

## Naming

`<lang>__hyph_<name>.dic`, where the part before `__` is the locale directory
name (corresponds to the CSS `lang` attribute, e.g. `en-US`, `de-1996`).

## License status (important)

- These files entered mozilla-central after 2016; files without a standalone
  license header are **treated as MPL-2.0 under Mozilla policy** (within the
  Servo `deny.toml` allowlist);
- **Per-language original license files are downloaded to `licenses/<lang>/`**;
  audit conclusions are in `../THIRD_PARTY_LICENSES.md` (key points: **it is
  LGPL+LPPL copyleft and carries distribution compatibility risk**; en-US/bg are
  BSD-style; 10 Indic/Southeast Asian languages are MIT; the rest are mostly
  LPPL hyph-utf8 TeX patterns);
- The en-US license chain has been audited (BSD-style + plain-TeX public domain
  + TUGboat free-use), see `README_hyph_en_US.txt` (kept in this directory);
- The per-language `.hyf` exception files are **not downloaded**: they are
  Mozilla-compiled binaries (magic `Hyf0`) and are not used in this phase.

## Verification

All 46 dictionaries parse without panic via the `Dictionary::parse` reference
implementation (46/46 UTF-8). Latin-script languages were spot-checked with
"hyphenation", Cyrillic/Devanagari and others with native sample words, and
en-US output matches pyphen (the authoritative libhyphen port) word for word.
