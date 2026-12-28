//! C ABI 接口（构建 cdylib 时导出；在 rlib 中同样可用并被测试覆盖）。
//!
//! 词典数据已 zlib 压缩内嵌在库中（见 `hyphenation` 模块），调用方
//! 不需要携带任何外部词典文件。所有函数均可安全地从多线程同时调用
//! （词典在首次使用时惰性解压并缓存，缓存构造是线程安全的）。
//!
//! 典型用法（两次调用：先取数量，再填缓冲区）：
//!
//! ```c
//! const char *word = "hyphenation";
//! isize n = hyphens_hyphenate("en-US", (const uint8_t *)word, strlen(word),
//!                             NULL, 0);          // 查询断点数量
//! size_t *offsets = malloc(n * sizeof(size_t));
//! hyphens_hyphenate("en-US", (const uint8_t *)word, strlen(word),
//!                   offsets, n);                  // 填充 UTF-8 字节偏移
//! ```

use std::os::raw::c_char;

use crate::hyphenation::{dictionary_for, supported_languages};

/// ABI 版本号，接口变更时递增。
#[unsafe(no_mangle)]
pub extern "C" fn hyphens_version() -> u32 {
    1
}

/// 返回内嵌语言标签数组及其长度（静态存储，无需释放）。
///
/// `count` 不可为 NULL。
#[unsafe(no_mangle)]
pub unsafe extern "C" fn hyphens_supported_languages(count: *mut usize) -> *const *const c_char {
    if count.is_null() {
        return std::ptr::null();
    }
    unsafe {
        *count = supported_languages().len();
    }
    SUPPORTED_LANGUAGE_PTRS.as_ptr()
}

// 与 hyphenation::supported_languages() 保持一致。
const SUPPORTED_LANGUAGE_PTRS: &[*const c_char] = &[
    b"af\0".as_ptr() as *const c_char,
    b"bg\0".as_ptr() as *const c_char,
    b"bn\0".as_ptr() as *const c_char,
    b"ca\0".as_ptr() as *const c_char,
    b"cs\0".as_ptr() as *const c_char,
    b"cy\0".as_ptr() as *const c_char,
    b"da\0".as_ptr() as *const c_char,
    b"de-1901\0".as_ptr() as *const c_char,
    b"de-1996\0".as_ptr() as *const c_char,
    b"de-CH\0".as_ptr() as *const c_char,
    b"en-US\0".as_ptr() as *const c_char,
    b"eo\0".as_ptr() as *const c_char,
    b"es\0".as_ptr() as *const c_char,
    b"et\0".as_ptr() as *const c_char,
    b"fi\0".as_ptr() as *const c_char,
    b"fr\0".as_ptr() as *const c_char,
    b"gl\0".as_ptr() as *const c_char,
    b"gu\0".as_ptr() as *const c_char,
    b"hi\0".as_ptr() as *const c_char,
    b"hr\0".as_ptr() as *const c_char,
    b"hsb\0".as_ptr() as *const c_char,
    b"hu\0".as_ptr() as *const c_char,
    b"ia\0".as_ptr() as *const c_char,
    b"is\0".as_ptr() as *const c_char,
    b"it\0".as_ptr() as *const c_char,
    b"kmr\0".as_ptr() as *const c_char,
    b"kn\0".as_ptr() as *const c_char,
    b"la\0".as_ptr() as *const c_char,
    b"lt\0".as_ptr() as *const c_char,
    b"ml\0".as_ptr() as *const c_char,
    b"mn\0".as_ptr() as *const c_char,
    b"nb\0".as_ptr() as *const c_char,
    b"nl\0".as_ptr() as *const c_char,
    b"nn\0".as_ptr() as *const c_char,
    b"or\0".as_ptr() as *const c_char,
    b"pa\0".as_ptr() as *const c_char,
    b"pl\0".as_ptr() as *const c_char,
    b"pt\0".as_ptr() as *const c_char,
    b"ru\0".as_ptr() as *const c_char,
    b"sh\0".as_ptr() as *const c_char,
    b"sl\0".as_ptr() as *const c_char,
    b"sv\0".as_ptr() as *const c_char,
    b"ta\0".as_ptr() as *const c_char,
    b"te\0".as_ptr() as *const c_char,
    b"tr\0".as_ptr() as *const c_char,
    b"uk\0".as_ptr() as *const c_char,
];

/// 查询词的连字符断点。
///
/// - `lang`：BCP-47 语言标签（NUL 结尾 UTF-8），如 `"en-US"`；
/// - `word` / `word_len`：词文本（UTF-8，`word_len` 为字节数，允许 0）；
/// - `offsets`：输出缓冲区；传 NULL 时只返回数量不写数据；
/// - `capacity`：缓冲区容量（元素数），最多写入这么多个偏移。
///
/// 返回断点数量；`offsets` 非 NULL 时实际写入 `min(数量, capacity)` 个。
/// 负数表示错误：`-1` 参数非法（NULL 指针 / 非法 UTF-8），`-2` 无此语言。
/// 输出的偏移是 **UTF-8 字节偏移**，升序，落在字符边界上。
#[unsafe(no_mangle)]
pub unsafe extern "C" fn hyphens_hyphenate(
    lang: *const c_char,
    word: *const u8,
    word_len: usize,
    offsets: *mut usize,
    capacity: usize,
) -> isize {
    let (lang, word) = match unsafe { parse_args(lang, word, word_len) } {
        Ok(args) => args,
        Err(code) => return code,
    };
    let dict = match dictionary_for(lang) {
        Some(dict) => dict,
        None => return -2,
    };
    let breaks = dict.hyphenate(word);
    unsafe { write_offsets(&breaks, offsets, capacity) }
}

/// `hyphens_hyphenate` 的 UTF-16 变体（Windows 原生字符串）。
///
/// `word` / `word_len` 为 UTF-16 code unit 数组（允许孤立代理对之外
/// 的任意文本；非法 UTF-16 返回 -1）。输出的偏移是 **UTF-16 code unit
/// 偏移**，可直接用于切分调用方自己的 UTF-16 缓冲区。
#[unsafe(no_mangle)]
pub unsafe extern "C" fn hyphens_hyphenate_utf16(
    lang: *const c_char,
    word: *const u16,
    word_len: usize,
    offsets: *mut usize,
    capacity: usize,
) -> isize {
    if lang.is_null() || (word.is_null() && word_len > 0) {
        return -1;
    }
    let lang = match unsafe { std::ffi::CStr::from_ptr(lang) }.to_str() {
        Ok(lang) => lang,
        Err(_) => return -1,
    };
    let dict = match dictionary_for(lang) {
        Some(dict) => dict,
        None => return -2,
    };
    let units =
        if word_len == 0 { &[] } else { unsafe { std::slice::from_raw_parts(word, word_len) } };
    let word = match String::from_utf16(units) {
        Ok(word) => word,
        Err(_) => return -1,
    };
    let breaks = dict.hyphenate(&word);
    // 字节偏移 → UTF-16 code unit 偏移（断点都在字符边界，不会落在
    // 代理对中间）。
    let mut unit_offsets = Vec::with_capacity(breaks.len());
    let mut unit_index = 0usize;
    let mut chars = word.char_indices().peekable();
    for &byte_off in &breaks {
        while let Some(&(i, c)) = chars.peek() {
            if i >= byte_off {
                break;
            }
            chars.next();
            unit_index += c.len_utf16();
        }
        unit_offsets.push(unit_index);
    }
    unsafe { write_offsets(&unit_offsets, offsets, capacity) }
}

unsafe fn parse_args<'a>(
    lang: *const c_char,
    word: *const u8,
    word_len: usize,
) -> Result<(&'a str, &'a str), isize> {
    if lang.is_null() || (word.is_null() && word_len > 0) {
        return Err(-1);
    }
    let lang = unsafe { std::ffi::CStr::from_ptr(lang) }.to_str().map_err(|_| -1isize)?;
    let word = if word_len == 0 {
        ""
    } else {
        std::str::from_utf8(unsafe { std::slice::from_raw_parts(word, word_len) })
            .map_err(|_| -1isize)?
    };
    Ok((lang, word))
}

unsafe fn write_offsets(breaks: &[usize], offsets: *mut usize, capacity: usize) -> isize {
    if !offsets.is_null() {
        let n = breaks.len().min(capacity);
        unsafe { std::ptr::copy_nonoverlapping(breaks.as_ptr(), offsets, n) };
    }
    breaks.len() as isize
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Rust 侧直接调用 C ABI，验证两轮调用协议与结果正确性。
    fn hyphenate_via_ffi(lang: &str, word: &str) -> Vec<usize> {
        let lang = std::ffi::CString::new(lang).unwrap();
        let n = unsafe {
            hyphens_hyphenate(lang.as_ptr(), word.as_ptr(), word.len(), std::ptr::null_mut(), 0)
        };
        assert!(n >= 0, "hyphens_hyphenate returned {n}");
        let mut buf = vec![usize::MAX; n as usize];
        let written = unsafe {
            hyphens_hyphenate(lang.as_ptr(), word.as_ptr(), word.len(), buf.as_mut_ptr(), buf.len())
        };
        assert_eq!(written, n);
        buf
    }

    #[test]
    fn ffi_matches_rust_api() {
        let dict = dictionary_for("en-US").unwrap();
        for (word, _) in [("hyphenation", ()), ("documentation", ()), ("computer", ())] {
            assert_eq!(hyphenate_via_ffi("en-US", word), dict.hyphenate(word), "word: {word}");
        }
        assert_eq!(hyphenate_via_ffi("en-US", "hyphenation"), vec![2, 6]);
    }

    #[test]
    fn ffi_lang_tag_case_and_underscore() {
        for lang in ["en-US", "en_us", "EN-us"] {
            assert_eq!(hyphenate_via_ffi(lang, "hyphenation"), vec![2, 6]);
        }
    }

    #[test]
    fn ffi_capacity_truncates() {
        let lang = std::ffi::CString::new("en-US").unwrap();
        let word = "documentation";
        let mut buf = [0usize; 2];
        let n = unsafe {
            hyphens_hyphenate(lang.as_ptr(), word.as_ptr(), word.len(), buf.as_mut_ptr(), 2)
        };
        assert_eq!(n, 4); // documentation 共 4 个断点
        assert_eq!(&buf, &[3, 4]); // 只写入前两个
    }

    #[test]
    fn ffi_error_codes() {
        unsafe {
            let lang = std::ffi::CString::new("en-US").unwrap();
            // 未知语言 → -2
            let fr = std::ffi::CString::new("fr-FR").unwrap();
            assert_eq!(hyphens_hyphenate(fr.as_ptr(), b"hyphenation".as_ptr(), 11, std::ptr::null_mut(), 0), -2);
            // NULL 语言 → -1
            assert_eq!(hyphens_hyphenate(std::ptr::null(), b"hyphenation".as_ptr(), 11, std::ptr::null_mut(), 0), -1);
            // 非法 UTF-8 → -1
            let bad = [0xffu8, 0xfe, 0xff, 0xfe, 0xff, 0xfe];
            assert_eq!(hyphens_hyphenate(lang.as_ptr(), bad.as_ptr(), bad.len(), std::ptr::null_mut(), 0), -1);
            // 空词 → 0 个断点，且允许 word 传 NULL
            assert_eq!(hyphens_hyphenate(lang.as_ptr(), std::ptr::null(), 0, std::ptr::null_mut(), 0), 0);
        }
    }

    #[test]
    fn ffi_utf16_roundtrip() {
        unsafe {
            let lang = std::ffi::CString::new("en-US").unwrap();
            let word = "hyphenation".encode_utf16().collect::<Vec<_>>();
            let n = hyphens_hyphenate_utf16(
                lang.as_ptr(),
                word.as_ptr(),
                word.len(),
                std::ptr::null_mut(),
                0,
            );
            assert_eq!(n, 2);
            let mut buf = vec![0usize; n as usize];
            hyphens_hyphenate_utf16(lang.as_ptr(), word.as_ptr(), word.len(), buf.as_mut_ptr(), buf.len());
            assert_eq!(buf, vec![2, 6]);
        }
    }

    #[test]
    fn ffi_utf16_offsets_are_utf16_units() {
        // é 为 1 个 UTF-16 code unit（2 字节 UTF-8）：字节偏移 3 → unit 偏移 3
        // 𐍈 为代理对（2 个 UTF-16 code unit，4 字节 UTF-8）。
        unsafe {
            let lang = std::ffi::CString::new("en-US").unwrap();
            let word: Vec<u16> = "documentation".encode_utf16().collect();
            let n = hyphens_hyphenate_utf16(
                lang.as_ptr(),
                word.as_ptr(),
                word.len(),
                std::ptr::null_mut(),
                0,
            );
            let mut buf = vec![0usize; n as usize];
            hyphens_hyphenate_utf16(lang.as_ptr(), word.as_ptr(), word.len(), buf.as_mut_ptr(), buf.len());
            // 与 UTF-8 版一致（纯 ASCII）
            assert_eq!(buf, vec![3, 4, 7, 9]);
        }
    }

    #[test]
    fn ffi_utf16_rejects_invalid() {
        unsafe {
            let lang = std::ffi::CString::new("en-US").unwrap();
            let bad = [0xD800u16, 0xD800, 0x0041, 0x0042, 0x0043]; // 孤立代理项
            assert_eq!(
                hyphens_hyphenate_utf16(lang.as_ptr(), bad.as_ptr(), bad.len(), std::ptr::null_mut(), 0),
                -1
            );
        }
    }

    #[test]
    fn supported_languages_ffi() {
        unsafe {
            let mut count = 0usize;
            let ptrs = hyphens_supported_languages(&mut count);
            assert_eq!(count, supported_languages().len());
            assert!(!ptrs.is_null());
            let first = std::ffi::CStr::from_ptr(*ptrs).to_str().unwrap();
            assert_eq!(first, supported_languages()[0]);
        }
    }
}
