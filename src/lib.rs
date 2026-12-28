//! `hyphens`：Knuth–Liang hyphenation matcher（libhyphen `.dic` 格式），
//! Gecko 词典数据在编译期内嵌，运行时不依赖外部文件。

pub mod ffi;
pub mod hyphenation;

pub use hyphenation::{Dictionary, ParseError, dictionary_for, supported_languages};
