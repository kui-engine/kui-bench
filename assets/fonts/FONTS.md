# Font sources

English | [简体中文](FONTS.zh-CN.md)

`BenchSans-Regular.ttf` / `BenchSans-SemiBold.ttf` are generated from Noto Sans SC by `tools/build_fonts.py` (static instance + subset + rename). The license is the SIL Open Font License 1.1; the full text is `OFL.txt` in the same directory (unchanged from upstream).

- Source file: `ofl/notosanssc/NotoSansSC[wght].ttf` at google/fonts `a85815a42757630ce188fdad368c2dfc444d4773`, SHA-256 `a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da`
- fontTools 4.63.0; character set `charset.txt` (232 characters: printable ASCII plus every non-ASCII character used in the pages and the data)
- Renamed to Bench Sans: the Reserved Font Name "Source" is not used; the new name also keeps the frameworks from picking up a system font of the same name by mistake.

| File | Weight | SHA-256 |
|---|---:|---|
| `BenchSans-Regular.ttf` | 400 | `0999026f35cdb386b0d41744e7794aca20e052c1e817ec8cfaaeee37ed730b53` |
| `BenchSans-SemiBold.ttf` | 600 | `f9ce889a5f6a102c07b102aa4ac3ed9d249be6646d042b8fbb06adc680362977` |
