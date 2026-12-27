#include "flutter_window.h"

#include <flutter/standard_method_codec.h>

#include <optional>

#include "bench_host.h"
#include "flutter/generated_plugin_registrant.h"

FlutterWindow::FlutterWindow(const flutter::DartProject& project,
                             const std::vector<std::string>& args,
                             bool read_stdin)
    : project_(project), args_(args), read_stdin_(read_stdin) {}

FlutterWindow::~FlutterWindow() {}

bool FlutterWindow::OnCreate() {
  if (!Win32Window::OnCreate()) {
    return false;
  }

  // kui-bench：窗口已创建，engine 还没起 —— 这一刻作为 window 分段交给 Dart
  args_.push_back("--bench-q-window");
  args_.push_back(std::to_string(BenchQpc()));
  project_.set_dart_entrypoint_arguments(args_);

  RECT frame = GetClientArea();

  // The size here must match the window dimensions to avoid unnecessary surface
  // creation / destruction in the startup path.
  flutter_controller_ = std::make_unique<flutter::FlutterViewController>(
      frame.right - frame.left, frame.bottom - frame.top, project_);
  // Ensure that basic setup of the controller was successful.
  if (!flutter_controller_->engine() || !flutter_controller_->view()) {
    return false;
  }
  RegisterPlugins(flutter_controller_->engine());
  SetChildContent(flutter_controller_->view()->GetNativeWindow());

  // kui-bench：平台通道。Dart 调 'quit'（--update-path dart 时由 Dart 读 stdin，收到 quit 后叫 runner 关窗口）。
  channel_ = std::make_unique<flutter::MethodChannel<flutter::EncodableValue>>(
      flutter_controller_->engine()->messenger(), "bench/host",
      &flutter::StandardMethodCodec::GetInstance());
  channel_->SetMethodCallHandler(
      [this](const flutter::MethodCall<flutter::EncodableValue>& call,
             std::unique_ptr<flutter::MethodResult<flutter::EncodableValue>> result) {
        if (call.method_name() == "quit") {
          ::PostMessage(GetHandle(), WM_CLOSE, 0, 0);
          result->Success();
        } else {
          result->NotImplemented();
        }
      });
  if (read_stdin_) {
    BenchStartStdinThread(GetHandle());
  }

  flutter_controller_->engine()->SetNextFrameCallback([&]() {
    this->Show();
  });

  // Flutter can complete the first frame before the "show window" callback is
  // registered. The following call ensures a frame is pending to ensure the
  // window is shown. It is a no-op if the first frame hasn't completed yet.
  flutter_controller_->ForceRedraw();

  return true;
}

void FlutterWindow::OnDestroy() {
  channel_ = nullptr;
  if (flutter_controller_) {
    flutter_controller_ = nullptr;
  }

  Win32Window::OnDestroy();
}

LRESULT
FlutterWindow::MessageHandler(HWND hwnd, UINT const message,
                              WPARAM const wparam,
                              LPARAM const lparam) noexcept {
  // kui-bench：后台线程读到的命令在这里（窗口线程 = 平台线程）经平台通道推给 Dart
  if (message == kBenchCommandMessage) {
    std::unique_ptr<BenchCommand> cmd(reinterpret_cast<BenchCommand*>(lparam));
    if (channel_ && cmd) {
      flutter::EncodableMap args;
      if (cmd->name == "update") {
        args[flutter::EncodableValue("seq")] = flutter::EncodableValue(cmd->seq);
        args[flutter::EncodableValue("recv")] = flutter::EncodableValue(cmd->recv_qpc);
      } else {
        args[flutter::EncodableValue("path")] = flutter::EncodableValue(cmd->arg);
      }
      channel_->InvokeMethod(cmd->name,
                             std::make_unique<flutter::EncodableValue>(args));
    }
    return 0;
  }

  // Give Flutter, including plugins, an opportunity to handle window messages.
  if (flutter_controller_) {
    std::optional<LRESULT> result =
        flutter_controller_->HandleTopLevelWindowProc(hwnd, message, wparam,
                                                      lparam);
    if (result) {
      return *result;
    }
  }

  switch (message) {
    case WM_FONTCHANGE:
      flutter_controller_->engine()->ReloadSystemFonts();
      break;
  }

  return Win32Window::MessageHandler(hwnd, message, wparam, lparam);
}
