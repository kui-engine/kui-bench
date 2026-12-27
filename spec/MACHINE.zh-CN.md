# 测量机器

[English](MACHINE.md) | 简体中文

第一轮（2026-12-19）的全部数据都在这台机器上测。机器可读版本随每次测量写进 `results/raw/<框架>/<日期>/machine.json`（由 `harness/machine.py` 生成，只记型号与版本，不记机器名、用户名或网络信息）。

| 项 | 值 |
|---|---|
| CPU | Intel Core i7-11700K @ 3.60 GHz，8 核 16 线程 |
| 内存 | 32 GB（2 × 16 GB DDR4-2667） |
| 独立显卡 | NVIDIA GeForce GTX 1650（4 GB），驱动 32.0.15.6094 |
| 其他显示适配器 | Microsoft Remote Display Adapter（远程桌面）、两个虚拟显示驱动（OrayIddDriver、USB Mobile Monitor Virtual Display），本轮都不在桌面上 |
| 系统 | Windows 10 专业版 22H2（10.0.19045），64 位 |
| 存储 | 测评仓库、SDK、构建与缓存都在 G 盘：Samsung SSD 980 500 GB（NVMe）；系统盘 C 是另一块 NVMe（本轮只剩约 3 GB，不放任何测评文件） |
| 显示 | 会话经远程桌面使用：主显示器是远程显示适配器，2560 × 1440、**66 Hz**、32 位色、系统 DPI 96（缩放 100%） |
| 编译器 | Visual Studio 2022 生成工具，MSVC 19.43（装在 D 盘），CMake |
| Python | 3.13.3（依赖见 `harness/requirements.txt`） |
| Chrome（参考截图） | 157.0.8103.80（本机安装版，Playwright 无头驱动） |

## 对测量的影响

- **刷新率 66 Hz**：屏幕上能观察到的最短帧间隔约 15.2 ms，更新延迟与滚动帧间隔都带这个量化。
- **远程桌面**：桌面由远程显示适配器合成，不是 GTX 1650 直连显示器；被测程序自己的渲染仍可用独显（KUI 报告的后端是 Skia GPU / OpenGL）。远程桌面客户端最小化或锁屏时，会话不合成桌面画面，所有依赖截屏的测量都测不了（`spec/SPEC.zh-CN.md` §6.9）。
- **后台**：每项测量前后记系统 CPU、可用内存、VirtualBox 是否在跑、前台窗口（`spec/SPEC.zh-CN.md` §6.8）；本轮测量期间 VirtualBox 没有运行。
