// kui-bench 测量契约的 runner 一侧：QPC、stdout 打点、读 stdin 的后台线程（SPEC §5）。
#ifndef RUNNER_BENCH_HOST_H_
#define RUNNER_BENCH_HOST_H_

#include <windows.h>

#include <string>

// Windows QueryPerformanceCounter 的原始计数（与测量脚本、Dart 侧的 qpc() 同一时钟）。
long long BenchQpc();

// 向 stdout 写一行（追加换行，立即写出）。
void BenchEmit(const std::string& line);

// stdin 读到的一条命令，经 PostMessage 交回窗口线程（平台线程）。
struct BenchCommand {
  std::string name;  // update | dump | shot
  long long seq = 0;
  long long recv_qpc = 0;  // 后台线程读到这一行的 QPC
  std::string arg;     // dump / shot 的路径（UTF-8）
};

// 自定义窗口消息：lparam 是堆上的 BenchCommand*，接收方负责 delete。
constexpr UINT kBenchCommandMessage = WM_APP + 1;

// 启动读 stdin 的后台线程：一行一个命令；update / dump / shot 打包成 BenchCommand 投回 |window|，quit 与 stdin 关闭发 WM_CLOSE。
void BenchStartStdinThread(HWND window);

#endif  // RUNNER_BENCH_HOST_H_
