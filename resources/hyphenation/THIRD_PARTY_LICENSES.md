# Third-Party Licenses — hyphenation dictionaries

46 languages, copied from [mozilla/gecko-dev](https://github.com/mozilla/gecko-dev)
`intl/locales/<lang>/hyphenation/`. The original license file for each language is
vendored unmodified under `licenses/<lang>/`, alongside the `.dic` files.

## Per-language license audit (2026-12-28, gecko-dev master)

| Language | Original license | Source / notes |
|---|---|---|
| en-US | BSD-style | OpenOffice.org (converted by László Németh, v2010-02-23); based on plain-TeX `hyphen.tex` (public-domain-style) + TUGboat exceptions log |
| bg | BSD-style | Anton Zinoviev |
| fi | Public domain derivative | Finnish OpenOffice patterns |
| hu | MPL-2.0 | huhyphn package (nagybence/huhyphn) |
| bn, cs, gu, hi, kn, ml, or, pa, ta, te | MIT | [santhoshtr/hyphenation](https://github.com/santhoshtr/hyphenation) patterns |
| it | **LGPL + LPPL** | hyph-utf8 TeX patterns — **copyleft; distribution compatibility risk with MPL-2.0 projects, legal review required** |
| af, ca, cy, da, de-1901, de-1996, de-CH, eo, es, et, gl, hr, hsb, ia, is, kmr, la, lt, mn, pt, ru, sh, sl, sv, tr, uk | LPPL | hyph-utf8 / TeX patterns |
| fr, nb, nn, pl | hyph-utf8 terms | See the license text inside each `LICENSE` file |

Notes:

- All files entered mozilla-central after 2016 and are treated as MPL-2.0 under
  Mozilla policy when they carry no standalone license header; the table above
  reflects each language's **original** license chain, which takes precedence.
- **it (Italian) is dual copyleft (LGPL + LPPL)** and carries compatibility
  risk when combined with this project's MPL-2.0 code in distributed binaries;
  consider dropping the Italian dictionary for copyleft-sensitive distributions.
- The per-language `.hyf` exception files are not vendored (Mozilla-compiled
  `Hyf0` binary format, unsupported by this implementation).

## Code dependencies

- `miniz_oxide` (MIT license, pure Rust): inflates the embedded `.dic.zlib`
  dictionary blobs, see `Cargo.toml`.
