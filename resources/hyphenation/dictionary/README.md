# Gecko hyphenation dictionaries (暂存)

来源：`github.com/mozilla/gecko-dev`（mozilla-central 镜像）`intl/locales/<lang>/hyphenation/`。
下载时间：2026-12-28。共 46 种语言，约 2.8MB，全部声明 `UTF-8`。

## 命名

`<lang>__hyph_<name>.dic`，`__` 前为 locale 目录名（与 CSS `lang` 对应，如 `en-US`、`de-1996`）。

## 许可状态（重要）

- 这些文件在 mozilla-central 中 2016 年后入库，无独立许可头的文件**按 Mozilla 政策视为 MPL-2.0**（在 Servo `deny.toml` 允许列表内）；
- **逐语言原始许可文件已下载到 `licenses/<lang>/`**，核查结论见
  `../THIRD_PARTY_LICENSES.md`（要点：**it 为 LGPL+LPPL copyleft，有分发
  兼容性风险**；en-US/bg 为 BSD-style；10 种印度/东南亚语言为 MIT；其余
  多为 LPPL 的 hyph-utf8 TeX patterns）；
- en-US 的许可链已核查（BSD-style + plain-TeX 公有领域 + TUGboat 自由使用），见 `README_hyph_en_US.txt`（随本目录保存）；
- 各语言的 `.hyf` 例外文件**未下载**：是 Mozilla 编译的二进制（魔数 `Hyf0`），首期不使用。

## 验证

已用 `docs2/hyphenation-matcher-reference.rs` 的 `Dictionary::parse` 全量解析通过（46/46 UTF-8 无 panic）；
拉丁语系以 "hyphenation"、西里尔/天城文等以其本语言样本词验证产出合理断点；
en-US 与 pyphen（libhyphen 权威移植）输出逐词一致。
