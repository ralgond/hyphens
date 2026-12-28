# hyphens

Text hyphenation for Rust: a self-contained Knuth–Liang hyphenation
matcher with 46 libhyphen-format dictionaries embedded in the compiled library.

- Zero external files at runtime — dictionaries are zlib-compressed and
  embedded into the rlib/binary at compile time.
- One dependency: [`miniz_oxide`](https://crates.io/crates/miniz_oxide)
  (pure Rust, used only to inflate the embedded dictionaries).
- Case-insensitive, UTF-8 safe, thread-safe (dictionaries are lazily inflated
  and parsed once, then shared).
- Rust API plus a plain C ABI (UTF-8 and UTF-16 entry points).

## Algorithm

The matcher implements Frank Liang's Knuth–Liang hyphenation algorithm
("Word Hy-phen-a-tion by Com-put-er", Stanford, 1983), as used by TeX and
libhyphen. The implementation is written from Liang's published description
and does not copy code from libhyphen, hunspell, or the `hyphenation` crate.

Dictionaries are libhyphen `.dic` files (Knuth–Liang numbered patterns, e.g.
`.a2ch4`, plus optional exception words such as `ta-ble`). Hyphenating a word
works as follows:

1. The word is lowercased and padded with `.` at both ends to mark word
   boundaries.
2. Every substring of the padded word is looked up in the pattern table
   (patterns are stored by their digit-free text, e.g. `.ach`). Each pattern
   carries digits between characters that score the gaps it covers; where
   several patterns cover the same gap, the highest digit wins.
3. A gap with an **odd** score is a legal break; an even score suppresses it.
4. Exceptions (`.dic` lines containing `-`) override pattern matching.
5. Breaks are filtered by `LEFTHYPHENMIN` / `RIGHTHYPHENMIN` from the
   `.dic` header (default 2 / 3): at least that many characters must remain
   on each side of the hyphen.

The returned break points are **byte offsets** into the original word
(ascending, always on character boundaries), suitable for slicing the word
directly. `Dictionary::hyphenate("hyphenation")` for en-US returns
`[2, 6]` — i.e. `hy-phen-ation` (offsets 2 and 6). Matching is
O(word length × max pattern length) per word and fast enough for layout
engines; the resulting break opportunities would typically be measured
against a line width by the caller.

## Dictionaries

Dictionary data is copied from
[mozilla/gecko-dev](https://github.com/mozilla/gecko-dev)
`intl/locales/*/hyphenation/` (MPL-2.0; see
[`resources/hyphenation/dictionary/`](resources/hyphenation/dictionary) for
per-language license notes) and embedded at compile time:

| Form | Size |
|---|---|
| 46 languages, raw `.dic` text | ~2.8 MB |
| Embedded (zlib level 9, `include_bytes!`) | ~1.1 MB |

Each language inflates to a parsed `Dictionary` in memory on first use and is
cached for the lifetime of the process. The en-US dictionary is ~106 KB raw
(~43 KB compressed); the largest (Hungarian) is ~680 KB raw (~258 KB
compressed). Language tags are BCP-47 (`"en-US"`, `"de-1996"`, `"nb"`, …).

## Usage

### Rust

Add the crate to your project (path/git dependency), then:

```rust
use hyphens::{dictionary_for, supported_languages};

// List the 46 embedded language tags.
for lang in supported_languages() {
    println!("{lang}");
}

// Get the lazily-initialized dictionary for a language.
let dict = dictionary_for("en-US").unwrap();

// Break points are ascending UTF-8 byte offsets into the word.
assert_eq!(dict.hyphenate("hyphenation"), vec![2, 6]);
assert_eq!(&"hyphenation"[..2], "hy");
assert_eq!(&"hyphenation"[2..6], "phen");

// Language tags are case-insensitive and accept '_' or '-'.
assert!(dictionary_for("en_us").is_some());
// Unknown languages return None — degrade gracefully (no hyphenation).
assert!(dictionary_for("fr-FR").is_none());
```

You can also parse your own `.dic` text (e.g. a custom dictionary) with
`Dictionary::parse(dic_text, None)`; note that Gecko's compiled binary `.hyf`
exception files (magic `Hyf0`) are not supported, while plain exception words
embedded in `.dic` files work.

## Adding or updating a dictionary

1. Place the `hyph_<lang>.dic` file in `resources/hyphenation/dictionary/`
   (naming: `<lang>__hyph_<name>.dic`).
2. Run `python tools/compress_dictionaries.py` to regenerate the
   `.dic.zlib` blobs (with a built-in inflate round-trip check).
3. Add an `include_bytes!` entry in `src/hyphenation.rs` and the matching
   entries in `supported_languages()` and `SUPPORTED_LANGUAGE_PTRS`.

## Tests

```sh
cargo test
```

Unit tests cover pattern scoring (odd/even, max-digit arbitration), word-edge
anchoring, exception words, minimum-length clipping, multi-byte offsets, the
two-call FFI protocol, and all 46 embedded dictionaries end to end
(inflate → parse → hyphenate with invariant checks).
