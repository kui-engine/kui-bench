# 字体来源

[English](FONTS.md) | 简体中文

`BenchSans-Regular.ttf` / `BenchSans-SemiBold.ttf` 由 `tools/build_fonts.py` 从 Noto Sans SC 生成（静态实例 + 子集 + 改名），许可证是 SIL Open Font License 1.1，原文见同目录 `OFL.txt`（上游原样）。

- 源文件：google/fonts `a85815a42757630ce188fdad368c2dfc444d4773` 的 `ofl/notosanssc/NotoSansSC[wght].ttf`，SHA-256 `a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da`
- fontTools 4.63.0；字符集 `charset.txt`（232 个字符：可打印 ASCII + 页面与数据里的全部非 ASCII 字符）
- 改名为 Bench Sans：保留字体名（Reserved Font Name）"Source" 没有用到；改名也让各框架不会误用系统里装的同名字体。

| 文件 | 字重 | SHA-256 |
|---|---:|---|
| `BenchSans-Regular.ttf` | 400 | `0999026f35cdb386b0d41744e7794aca20e052c1e817ec8cfaaeee37ed730b53` |
| `BenchSans-SemiBold.ttf` | 600 | `f9ce889a5f6a102c07b102aa4ac3ed9d249be6646d042b8fbb06adc680362977` |
