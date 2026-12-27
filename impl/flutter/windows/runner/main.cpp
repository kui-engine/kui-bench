#include <flutter/dart_project.h>
#include <flutter/flutter_view_controller.h>
#include <windows.h>

#include <string>
#include <vector>

#include "bench_host.h"
#include "flutter_window.h"
#include "utils.h"

int APIENTRY wWinMain(_In_ HINSTANCE instance, _In_opt_ HINSTANCE prev,
                      _In_ wchar_t *command_line, _In_ int show_command) {
  // kui-bench：进程入口最早能取到的 QPC 时刻（SPEC §5.2 的 start）
  const long long t_start = BenchQpc();

  // Attach to console when present (e.g., 'flutter run') or create a
  // new console when running with a debugger.
  if (!::AttachConsole(ATTACH_PARENT_PROCESS) && ::IsDebuggerPresent()) {
    CreateAndAttachConsole();
  }

  // Initialize COM, so that it is available for use in the library and/or
  // plugins.
  ::CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);

  flutter::DartProject project(L"data");

  std::vector<std::string> command_line_arguments =
      GetCommandLineArguments();

  // kui-bench：--update-path dart 时由 Dart 自己读 stdin（对照路径），runner 不起读 stdin 的线程
  bool dart_reads_stdin = false;
  for (size_t i = 0; i + 1 < command_line_arguments.size(); i++) {
    if (command_line_arguments[i] == "--update-path" &&
        command_line_arguments[i + 1] == "dart") {
      dart_reads_stdin = true;
    }
  }
  // 三个 QPC 时刻交给 Dart（ready 行的 start / init / window 分段）；window 在窗口创建后由 FlutterWindow 追加
  command_line_arguments.push_back("--bench-q-start");
  command_line_arguments.push_back(std::to_string(t_start));
  command_line_arguments.push_back("--bench-q-init");
  command_line_arguments.push_back(std::to_string(BenchQpc()));

  FlutterWindow window(project, command_line_arguments, !dart_reads_stdin);
  Win32Window::Point origin(10, 10);
  Win32Window::Size size(1280, 800);  // 客户区 1280 x 800 逻辑像素，标题 Bench（SPEC §2）
  if (!window.Create(L"Bench", origin, size)) {
    return EXIT_FAILURE;
  }
  window.SetQuitOnClose(true);

  ::MSG msg;
  while (::GetMessage(&msg, nullptr, 0, 0)) {
    ::TranslateMessage(&msg);
    ::DispatchMessage(&msg);
  }

  ::CoUninitialize();
  BenchEmit("BENCH exit");
  return EXIT_SUCCESS;
}
