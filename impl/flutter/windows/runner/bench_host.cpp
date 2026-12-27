#include "bench_host.h"

#include <mutex>
#include <thread>

long long BenchQpc() {
  LARGE_INTEGER v;
  ::QueryPerformanceCounter(&v);
  return v.QuadPart;
}

void BenchEmit(const std::string& line) {
  static std::mutex lock;
  std::lock_guard<std::mutex> guard(lock);
  HANDLE out = ::GetStdHandle(STD_OUTPUT_HANDLE);
  if (out == nullptr || out == INVALID_HANDLE_VALUE) return;
  std::string text = line + "\n";
  DWORD written = 0;
  ::WriteFile(out, text.data(), static_cast<DWORD>(text.size()), &written, nullptr);
}

namespace {

void HandleLine(HWND window, std::string line, long long recv, long long* seq) {
  while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
  size_t sp = line.find(' ');
  std::string word = sp == std::string::npos ? line : line.substr(0, sp);
  std::string arg = sp == std::string::npos ? "" : line.substr(sp + 1);
  if (word == "quit") {
    ::PostMessage(window, WM_CLOSE, 0, 0);
    return;
  }
  if (word != "update" && word != "dump" && word != "shot") return;
  auto* cmd = new BenchCommand();
  cmd->name = word;
  cmd->recv_qpc = recv;
  cmd->arg = arg;
  if (word == "update") cmd->seq = ++*seq;
  if (!::PostMessage(window, kBenchCommandMessage, 0, reinterpret_cast<LPARAM>(cmd))) delete cmd;
}

void ReadLoop(HWND window) {
  HANDLE in = ::GetStdHandle(STD_INPUT_HANDLE);
  if (in == nullptr || in == INVALID_HANDLE_VALUE) return;
  std::string pending;
  long long seq = 0;
  char buf[4096];
  for (;;) {
    DWORD n = 0;
    if (!::ReadFile(in, buf, sizeof(buf), &n, nullptr) || n == 0) break;
    const long long recv = BenchQpc();
    pending.append(buf, n);
    size_t nl;
    while ((nl = pending.find('\n')) != std::string::npos) {
      HandleLine(window, pending.substr(0, nl), recv, &seq);
      pending.erase(0, nl + 1);
    }
  }
  ::PostMessage(window, WM_CLOSE, 0, 0);  // stdin 关闭
}

}  // namespace

void BenchStartStdinThread(HWND window) {
  std::thread(ReadLoop, window).detach();
}
