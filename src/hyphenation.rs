//! Knuth–Liang hyphenation matcher for libhyphen `.dic` dictionaries.
//!
//! 算法依据 Liang 公开文献（"Word Hy-phen-a-tion by Com-put-er", 1983）自写，
//! 未复制 libhyphen / hunspell / `hyphenation` crate 的任何代码。
//! 词典数据拷贝自 mozilla/gecko-dev `intl/locales/en-US/hyphenation/`
//! （BSD-style / 公有领域 / TUGboat 自由使用，详见 resources/hyphenation/dictionary/
//! README_hyph_en_US.txt），在编译期内嵌进 rlib，运行时不依赖外部文件。

use std::collections::HashMap;
use std::sync::OnceLock;

/// 内嵌词典表：BCP-47 语言标签 → zlib 压缩的 libhyphen `.dic` 数据。
///
/// 新增语言时：
/// 1. 把 `hyph_<lang>.dic` 放进 `resources/hyphenation/dictionary/`；
/// 2. 运行 `python tools/compress_dictionaries.py` 生成 `.dic.zlib`；
/// 3. 在此追加一行 `include_bytes!`。
const EMBEDDED_DICTIONARIES: &[(&str, &[u8])] = &[
    ("af", include_bytes!("../resources/hyphenation/dictionary/af__hyph_af.dic.zlib")),
    ("bg", include_bytes!("../resources/hyphenation/dictionary/bg__hyph_bg.dic.zlib")),
    ("bn", include_bytes!("../resources/hyphenation/dictionary/bn__hyph_bn.dic.zlib")),
    ("ca", include_bytes!("../resources/hyphenation/dictionary/ca__hyph_ca.dic.zlib")),
    ("cs", include_bytes!("../resources/hyphenation/dictionary/cs__hyph_cs.dic.zlib")),
    ("cy", include_bytes!("../resources/hyphenation/dictionary/cy__hyph_cy.dic.zlib")),
    ("da", include_bytes!("../resources/hyphenation/dictionary/da__hyph_da.dic.zlib")),
    ("de-1901", include_bytes!("../resources/hyphenation/dictionary/de-1901__hyph_de-1901.dic.zlib")),
    ("de-1996", include_bytes!("../resources/hyphenation/dictionary/de-1996__hyph_de-1996.dic.zlib")),
    ("de-CH", include_bytes!("../resources/hyphenation/dictionary/de-CH__hyph_de-CH.dic.zlib")),
    ("en-US", include_bytes!("../resources/hyphenation/dictionary/en-US__hyph_en_US.dic.zlib")),
    ("eo", include_bytes!("../resources/hyphenation/dictionary/eo__hyph_eo.dic.zlib")),
    ("es", include_bytes!("../resources/hyphenation/dictionary/es__hyph_es.dic.zlib")),
    ("et", include_bytes!("../resources/hyphenation/dictionary/et__hyph_et.dic.zlib")),
    ("fi", include_bytes!("../resources/hyphenation/dictionary/fi__hyph_fi.dic.zlib")),
    ("fr", include_bytes!("../resources/hyphenation/dictionary/fr__hyph_fr.dic.zlib")),
    ("gl", include_bytes!("../resources/hyphenation/dictionary/gl__hyph_gl.dic.zlib")),
    ("gu", include_bytes!("../resources/hyphenation/dictionary/gu__hyph_gu.dic.zlib")),
    ("hi", include_bytes!("../resources/hyphenation/dictionary/hi__hyph_hi.dic.zlib")),
    ("hr", include_bytes!("../resources/hyphenation/dictionary/hr__hyph_hr.dic.zlib")),
    ("hsb", include_bytes!("../resources/hyphenation/dictionary/hsb__hyph_hsb.dic.zlib")),
    ("hu", include_bytes!("../resources/hyphenation/dictionary/hu__hyph_hu.dic.zlib")),
    ("ia", include_bytes!("../resources/hyphenation/dictionary/ia__hyph_ia.dic.zlib")),
    ("is", include_bytes!("../resources/hyphenation/dictionary/is__hyph_is.dic.zlib")),
    ("it", include_bytes!("../resources/hyphenation/dictionary/it__hyph_it.dic.zlib")),
    ("kmr", include_bytes!("../resources/hyphenation/dictionary/kmr__hyph_kmr.dic.zlib")),
    ("kn", include_bytes!("../resources/hyphenation/dictionary/kn__hyph_kn.dic.zlib")),
    ("la", include_bytes!("../resources/hyphenation/dictionary/la__hyph_la.dic.zlib")),
    ("lt", include_bytes!("../resources/hyphenation/dictionary/lt__hyph_lt.dic.zlib")),
    ("ml", include_bytes!("../resources/hyphenation/dictionary/ml__hyph_ml.dic.zlib")),
    ("mn", include_bytes!("../resources/hyphenation/dictionary/mn__hyph_mn.dic.zlib")),
    ("nb", include_bytes!("../resources/hyphenation/dictionary/nb__hyph_nb.dic.zlib")),
    ("nl", include_bytes!("../resources/hyphenation/dictionary/nl__hyph_nl.dic.zlib")),
    ("nn", include_bytes!("../resources/hyphenation/dictionary/nn__hyph_nn.dic.zlib")),
    ("or", include_bytes!("../resources/hyphenation/dictionary/or__hyph_or.dic.zlib")),
    ("pa", include_bytes!("../resources/hyphenation/dictionary/pa__hyph_pa.dic.zlib")),
    ("pl", include_bytes!("../resources/hyphenation/dictionary/pl__hyph_pl.dic.zlib")),
    ("pt", include_bytes!("../resources/hyphenation/dictionary/pt__hyph_pt.dic.zlib")),
    ("ru", include_bytes!("../resources/hyphenation/dictionary/ru__hyph_ru.dic.zlib")),
    ("sh", include_bytes!("../resources/hyphenation/dictionary/sh__hyph_sh.dic.zlib")),
    ("sl", include_bytes!("../resources/hyphenation/dictionary/sl__hyph_sl.dic.zlib")),
    ("sv", include_bytes!("../resources/hyphenation/dictionary/sv__hyph_sv.dic.zlib")),
    ("ta", include_bytes!("../resources/hyphenation/dictionary/ta__hyph_ta.dic.zlib")),
    ("te", include_bytes!("../resources/hyphenation/dictionary/te__hyph_te.dic.zlib")),
    ("tr", include_bytes!("../resources/hyphenation/dictionary/tr__hyph_tr.dic.zlib")),
    ("uk", include_bytes!("../resources/hyphenation/dictionary/uk__hyph_uk.dic.zlib")),
];

/// `.dic` 解析失败的原因。
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ParseError {
    /// 词典内容为空（无任何模式行）。
    Empty,
    /// 传入了不支持的例外文件。Gecko 的 `hyph_*.hyf` 是 Mozilla 编译的
    /// 二进制（魔数 `Hyf0`），本实现只支持 `.dic` 文本内嵌的例外词。
    UnsupportedExceptionFormat,
}

impl std::fmt::Display for ParseError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            ParseError::Empty => write!(f, "dictionary contains no patterns"),
            ParseError::UnsupportedExceptionFormat => {
                write!(f, "compiled .hyf exception files (Hyf0) are not supported")
            },
        }
    }
}

impl std::error::Error for ParseError {}

/// libhyphen `.dic` 词典：Knuth–Liang 数字模式集合 + 最少字符数约束。
#[derive(Debug)]
pub struct Dictionary {
    /// key：模式去掉数字后的字符序列；value：各间隙分数（长度 = key 字符数 + 1）
    patterns: HashMap<String, Vec<u8>>,
    /// 例外词（小写，去 '-'）→ 可断字节偏移（升序）
    exceptions: HashMap<String, Vec<usize>>,
    min_left: usize,  // LEFTHYPHENMIN：断点左侧最少字符数
    min_right: usize, // RIGHTHYPHENMIN：断点右侧最少字符数
    max_pattern_len: usize,
}

impl Dictionary {
    /// 解析 libhyphen `.dic` 文本。
    ///
    /// 头字段只取 `LEFTHYPHENMIN` / `RIGHTHYPHENMIN`（缺省 2 / 3）；
    /// 含 `-` 且无数字的行是例外词（`ta-ble`）；其余为 Knuth–Liang 模式（`.a2ch4`）。
    /// `hyf` 参数对应 Gecko 的二进制例外文件，本实现不支持，传 `Some` 会返回
    /// [`ParseError::UnsupportedExceptionFormat`]；`.dic` 文本内嵌的例外词始终生效。
    pub fn parse(dic: &str, hyf: Option<&str>) -> Result<Dictionary, ParseError> {
        if hyf.is_some() {
            return Err(ParseError::UnsupportedExceptionFormat);
        }

        let mut patterns: HashMap<String, Vec<u8>> = HashMap::new();
        let mut exceptions: HashMap<String, Vec<usize>> = HashMap::new();
        let (mut min_left, mut min_right) = (2usize, 3usize);
        let mut saw_pattern = false;

        for raw in dic.lines() {
            let line = raw.trim();
            if line.is_empty() {
                continue;
            }
            let mut parts = line.split_whitespace();
            match parts.next() {
                Some("LEFTHYPHENMIN") => {
                    min_left = parts.next().and_then(|v| v.parse().ok()).unwrap_or(2);
                },
                Some("RIGHTHYPHENMIN") => {
                    min_right = parts.next().and_then(|v| v.parse().ok()).unwrap_or(3);
                },
                Some(_) if !line.chars().any(|c| c.is_ascii_digit()) && line.contains('-') => {
                    // 例外词：'-' 标记可断点
                    let word: String = line.chars().filter(|&c| c != '-').collect();
                    let mut offsets = Vec::new();
                    let mut byte = 0usize;
                    for c in line.chars() {
                        if c == '-' {
                            offsets.push(byte);
                        } else {
                            byte += c.len_utf8();
                        }
                    }
                    exceptions.insert(word.to_lowercase(), offsets);
                },
                Some(_) => {
                    // 模式行：数字标注其后字符前的间隙；句点是词边界标记
                    let chars: Vec<char> = line.chars().collect();
                    let mut pchars = Vec::with_capacity(chars.len());
                    let mut digits = vec![0u8; chars.len() + 1];
                    let mut boundary = 0usize;
                    for c in chars {
                        if let Some(d) = c.to_digit(10) {
                            digits[boundary] = d as u8; // 同位置后写覆盖先写
                        } else {
                            pchars.push(c);
                            boundary += 1;
                        }
                    }
                    digits.truncate(pchars.len() + 1);
                    patterns.insert(pchars.into_iter().collect(), digits);
                    saw_pattern = true;
                },
                None => {},
            }
        }

        if !saw_pattern {
            return Err(ParseError::Empty);
        }

        let max_pattern_len = patterns.keys().map(|k| k.chars().count()).max().unwrap_or(0);
        Ok(Dictionary { patterns, exceptions, min_left, min_right, max_pattern_len })
    }

    /// `LEFTHYPHENMIN`：断点左侧最少字符数。
    pub fn min_left(&self) -> usize {
        self.min_left
    }

    /// `RIGHTHYPHENMIN`：断点右侧最少字符数。
    pub fn min_right(&self) -> usize {
        self.min_right
    }

    /// 返回可断点的字节偏移（升序）。大小写不敏感；例外词优先于模式；
    /// 仅返回满足 `LEFTHYPHENMIN` / `RIGHTHYPHENMIN` 的点。
    pub fn hyphenate(&self, word: &str) -> Vec<usize> {
        // 少于 min_left+min_right 个字符的词不可能存在满足两侧最小长度的断点
        //（5 字符词可在 2|3 处断，因此用 < 而非 <=）。
        if word.chars().count() < self.min_left + self.min_right {
            return Vec::new();
        }

        // 例外：词长相等时才套用（大小写映射不改变长度的情形）
        let lower = word.to_lowercase();
        if let Some(offsets) = self.exceptions.get(&lower) {
            if lower.len() == word.len() {
                return offsets.clone();
            }
        }

        // 两端补 '.' 作为词边界；查表用小写副本实现大小写不敏感（偏移按原词计算）
        let word_lower = word.to_lowercase();
        let mut padded: Vec<char> = Vec::with_capacity(word.chars().count() + 2);
        let mut padded_lower: Vec<char> = Vec::with_capacity(word.chars().count() + 2);
        padded.push('.');
        padded_lower.push('.');
        for (a, b) in word.chars().zip(word_lower.chars()) {
            padded.push(a);
            padded_lower.push(b);
        }
        padded.push('.');
        padded_lower.push('.');
        let n = padded.len();

        // 每个间隙的得分：所有覆盖该间隙的模式取最大数字
        let mut scores = vec![0u8; n + 1];
        for i in 0..n {
            let upper = (i + self.max_pattern_len + 1).min(n + 1);
            for j in i + 1..upper {
                let key: String = padded_lower[i..j].iter().collect();
                if let Some(digits) = self.patterns.get(&key) {
                    for (k, &v) in digits.iter().enumerate() {
                        let pos = i + k;
                        if v > scores[pos] {
                            scores[pos] = v;
                        }
                    }
                }
            }
        }

        // 内部间隙（2..=n-2）：奇数分可断，且两侧满足最小字符数
        // 字节偏移表：boundary_bytes[k] = 原词前 k 个字符的字节长度
        let mut boundary_bytes = Vec::with_capacity(word.chars().count() + 1);
        boundary_bytes.push(0);
        for c in word.chars() {
            boundary_bytes.push(boundary_bytes.last().unwrap() + c.len_utf8());
        }

        let mut breaks = Vec::new();
        for b in 2..n - 1 {
            if scores[b] % 2 == 1 {
                let left = b - 1;      // 断点左侧字符数
                let right = n - 1 - b; // 断点右侧字符数
                if left >= self.min_left && right >= self.min_right {
                    breaks.push(boundary_bytes[b - 1]);
                }
            }
        }
        breaks
    }
}

/// 内嵌词典支持的全部语言标签（BCP-47），如 `"en-US"`。
pub fn supported_languages() -> &'static [&'static str] {
    // 与 EMBEDDED_DICTIONARIES 的 key 保持一致（46 种，来自 gecko-dev
    // intl/locales/*/hyphenation/，见 resources/hyphenation/dictionary/README.md）
    const SUPPORTED: &[&str] = &[
        "af", "bg", "bn", "ca", "cs", "cy", "da", "de-1901", "de-1996", "de-CH",
        "en-US", "eo", "es", "et", "fi", "fr", "gl", "gu", "hi", "hr", "hsb",
        "hu", "ia", "is", "it", "kmr", "kn", "la", "lt", "ml", "mn", "nb", "nl",
        "nn", "or", "pa", "pl", "pt", "ru", "sh", "sl", "sv", "ta", "te", "tr",
        "uk",
    ];
    SUPPORTED
}

/// 按语言标签取内嵌词典（惰性解压 + 解析，全程只进行一次）。
///
/// 接受 `"en-US"` / `"en_US"` 两种写法，大小写不敏感；未命中返回 `None`
/// （调用方应静默降级为不 hyphenate）。
pub fn dictionary_for(lang: &str) -> Option<&'static Dictionary> {
    static CACHE: OnceLock<HashMap<String, Dictionary>> = OnceLock::new();
    let cache = CACHE.get_or_init(|| {
        EMBEDDED_DICTIONARIES
            .iter()
            .map(|(lang, compressed)| {
                let raw = miniz_oxide::inflate::decompress_to_vec_zlib(compressed)
                    .unwrap_or_else(|e| {
                        panic!("embedded dictionary {lang} failed to inflate: {e}")
                    });
                let dic = String::from_utf8(raw)
                    .unwrap_or_else(|_| panic!("embedded dictionary {lang} is not UTF-8"));
                let dict = Dictionary::parse(&dic, None)
                    .unwrap_or_else(|e| panic!("embedded dictionary {lang} failed to parse: {e}"));
                (lang.to_lowercase().replace('-', "_"), dict)
            })
            .collect()
    });
    cache.get(&lang.to_lowercase().replace('-', "_"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn toy() -> Dictionary {
        Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\nhy3ph\nhe2n\nforbid-den\n", None)
            .unwrap()
    }

    #[test]
    fn odd_score_breaks_even_suppresses() {
        // ".hyphen."：hy3ph 在 y|p 间隙给 3 分（奇，可断）；he2n 给 2 分（偶，抑制）
        assert_eq!(toy().hyphenate("hyphen"), vec![2]);
    }

    #[test]
    fn case_insensitive() {
        assert_eq!(toy().hyphenate("HYPHEN"), vec![2]);
    }

    #[test]
    fn exceptions_win() {
        assert_eq!(toy().hyphenate("forbidden"), vec![6]);
    }

    #[test]
    fn min_limits_clip_breaks() {
        let dict =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 3\nhy3ph\n", None).unwrap();
        // 短词整体被最小长度拒绝
        assert!(dict.hyphenate("hyp").is_empty());
    }

    #[test]
    fn empty_dic_is_an_error() {
        assert_eq!(Dictionary::parse("", None).unwrap_err(), ParseError::Empty);
    }

    #[test]
    fn hyf_is_rejected() {
        let err = Dictionary::parse("hy3ph\n", Some("Hyf0...")).unwrap_err();
        assert_eq!(err, ParseError::UnsupportedExceptionFormat);
    }

    #[test]
    fn embedded_en_us_matches_pyphen_vectors() {
        // 向量经 pyphen（libhyphen 权威移植）用同款 en-US 词典核对，
        // 按 .dic 头 LEFTHYPHENMIN=2 / RIGHTHYPHENMIN=3。
        let dict = dictionary_for("en-US").unwrap();
        assert_eq!(dict.hyphenate("hyphenation"), vec![2, 6]);
        assert_eq!(dict.hyphenate("documentation"), vec![3, 4, 7, 9]);
        assert_eq!(dict.hyphenate("computer"), vec![3]);
    }

    #[test]
    fn embedded_lookup_is_case_insensitive() {
        let dict = dictionary_for("en-US").unwrap();
        assert_eq!(dict.hyphenate("CAPITAL"), dict.hyphenate("capital"));
        assert!(!dict.hyphenate("CAPITAL").is_empty());
    }

    #[test]
    fn language_tag_normalization() {
        assert!(dictionary_for("en-US").is_some());
        assert!(dictionary_for("en_us").is_some());
        assert!(dictionary_for("EN-US").is_some());
        assert!(dictionary_for("fr-FR").is_none());
    }

    #[test]
    fn overlapping_patterns_take_max_digit() {
        // "ab1c" 在 b|c 间隙给 1 分（奇，可断）；"b2c" 给 2 分（偶，抑制）。
        // 两模式覆盖同一间隙时取最大 → 2 分压制断点。
        let dict =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\nab1c\n", None).unwrap();
        assert_eq!(dict.hyphenate("abc"), vec![2]);
        let suppressed =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\nab1c\nb2c\n", None)
                .unwrap();
        assert!(suppressed.hyphenate("abc").is_empty());
    }

    #[test]
    fn boundary_dot_anchors_pattern_to_word_edge() {
        // ".a1b" 只在词首（补点后紧跟 '.'）匹配；不带点的 "a1b" 匹配任意子串。
        let anchored =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\n.a1b\n", None).unwrap();
        assert_eq!(anchored.hyphenate("abc"), vec![1]); // ".abc." 词首命中
        assert!(anchored.hyphenate("zabc").is_empty()); // ".zabc." 无 ".a" 词首子串
        let floating =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\na1b\n", None).unwrap();
        assert_eq!(floating.hyphenate("zab"), vec![2]); // 词内 "ab" 命中
    }

    #[test]
    fn min_right_clips_tail_breaks() {
        // "abcd1e" 在 d|e 间隙给分；右侧只剩 "ef" 两个字符。
        let strict =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 3\nabcd1ef\n", None).unwrap();
        assert!(strict.hyphenate("abcdef").is_empty());
        let relaxed =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 2\nabcd1ef\n", None).unwrap();
        assert_eq!(relaxed.hyphenate("abcdef"), vec![4]);
    }

    #[test]
    fn min_left_clips_head_breaks() {
        // "a1bcdef" 在 a|b 间隙给分；左侧只有 1 个字符。
        let strict =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 3\na1bcdef\n", None).unwrap();
        assert!(strict.hyphenate("abcdef").is_empty());
        let relaxed =
            Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 3\na1bcdef\n", None).unwrap();
        assert_eq!(relaxed.hyphenate("abcdef"), vec![1]);
    }

    #[test]
    fn exception_with_multiple_hyphens_and_case() {
        let dict = Dictionary::parse(
            "UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 3\nal-go-ri-thm\n",
            None,
        )
        .unwrap();
        assert_eq!(dict.hyphenate("algorithm"), vec![2, 4, 6]);
        assert_eq!(dict.hyphenate("ALGORITHM"), vec![2, 4, 6]);
        assert_eq!(dict.hyphenate("Algorithm"), vec![2, 4, 6]);
    }

    #[test]
    fn exception_byte_offsets_are_multibyte_aware() {
        // é 为 2 字节：ab(2) - cdé(1+1+1+1+2=5) → 字节偏移 [2, 6]
        let dict = Dictionary::parse(
            "UTF-8\nLEFTHYPHENMIN 2\nRIGHTHYPHENMIN 3\nab-cdé-fghij\n",
            None,
        )
        .unwrap();
        assert_eq!(dict.hyphenate("abcdéfghij"), vec![2, 6]);
        // 确认返回的是字节偏移而非字符索引：字符索引应为 [2, 5]
        assert!(!dict.hyphenate("abcdéfghij").contains(&5));
    }

    #[test]
    fn multibyte_pattern_offsets_are_byte_offsets() {
        // a|éb 间隙 1 分（偏移 1）；é|b 间隙 1 分（偏移 1+2=3）
        let dict = Dictionary::parse("UTF-8\nLEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\na1é\né1b\n", None)
            .unwrap();
        assert_eq!(dict.hyphenate("aéb"), vec![1, 3]);
    }

    #[test]
    fn header_defaults_to_left_2_right_3() {
        let dict = Dictionary::parse("hy3ph\n", None).unwrap();
        assert_eq!(dict.min_left(), 2);
        assert_eq!(dict.min_right(), 3);
        // "hyph" 4 字符 < 2+3+1，默认最小长度拒绝
        assert!(dict.hyphenate("hyph").is_empty());
        // 显式放宽后同一模式可断
        let relaxed = Dictionary::parse("LEFTHYPHENMIN 1\nRIGHTHYPHENMIN 1\nhy3ph\n", None).unwrap();
        assert_eq!(relaxed.hyphenate("hyph"), vec![2]);
    }

    #[test]
    fn crlf_blank_lines_and_whitespace_tolerated() {
        let dic = "UTF-8\r\n\r\nLEFTHYPHENMIN 1  \r\nRIGHTHYPHENMIN 1\r\n   \r\nhy3ph\r\n";
        let dict = Dictionary::parse(dic, None).unwrap();
        assert_eq!(dict.hyphenate("hyphen"), vec![2]);
    }

    #[test]
    fn hyphenate_never_panics_on_garbage() {
        let dict = dictionary_for("en-US").unwrap();
        let long_a = "a".repeat(60);
        let long_z = "z".repeat(200);
        let garbage = [
            "", "-", "--", "...", "123", "1a2b3c", "a", "ab", "ABC-DEF", "a\u{00AD}b",
            "résumé", "naïve", "ﬁ", "ﬂex", "日本語のテキスト", "한국어텍스트",
            "a\u{0301}e\u{0302}iou", long_a.as_str(), long_z.as_str(),
            "hyphen\u{200B}ation", "\u{00AD}", " ",
        ];
        for word in garbage {
            for &off in &dict.hyphenate(word) {
                assert!(off < word.len());
                assert!(word.is_char_boundary(off));
            }
        }
    }

    #[test]
    fn very_long_word_is_handled() {
        // 向量经 pyphen 核对：raw [2,7,9,12,16,19,22,23,25,27]，按 2/3 过滤后如下
        let dict = dictionary_for("en-US").unwrap();
        let word = "antidisestablishmentarianism";
        assert_eq!(dict.hyphenate(word), vec![2, 7, 9, 12, 16, 19, 22, 23, 25]);
    }

    #[test]
    fn dictionary_for_returns_cached_instance() {
        let a = dictionary_for("en-US").unwrap();
        let b = dictionary_for("en_us").unwrap();
        let c = dictionary_for("EN-US").unwrap();
        assert!(std::ptr::eq(a, b));
        assert!(std::ptr::eq(a, c));
    }

    #[test]
    fn all_supported_languages_resolve() {
        for lang in supported_languages() {
            assert!(dictionary_for(lang).is_some(), "missing dictionary: {lang}");
        }
    }

    #[test]
    fn every_language_hyphenates_with_valid_invariants() {
        // 46 种内嵌词典全部走一遍解压 + 解析 + 匹配管线，
        // 断点必须升序、落在字符边界、满足该词典头的最小字符数约束。
        let samples = [
            "hyphenation",
            "internationalization",
            "Silbentrennung",
            "гипхенация",
            "हाइफ़नेशन",
            "日本語テキスト",
        ];
        for lang in supported_languages() {
            let dict = dictionary_for(lang).unwrap();
            for word in samples {
                let total = word.chars().count();
                let mut prev = 0usize;
                for &off in &dict.hyphenate(word) {
                    assert!(off > prev, "{lang}: offsets not ascending for {word}");
                    assert!(off < word.len(), "{lang}: offset out of bounds for {word}");
                    assert!(word.is_char_boundary(off), "{lang}: bad boundary for {word}");
                    let left = word[..off].chars().count();
                    assert!(left >= dict.min_left(), "{lang}: left < min_left for {word}");
                    assert!(total - left >= dict.min_right(), "{lang}: right < min_right for {word}");
                    prev = off;
                }
            }
        }
    }
}
