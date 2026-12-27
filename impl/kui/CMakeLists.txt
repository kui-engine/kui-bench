cmake_minimum_required(VERSION 3.20)
project(kui_bench_kui CXX)

# KUI 一侧只用公开的 C++ Wrapper SDK 3.62.1：-DKuiC_DIR=<解包后的 Wrapper 包>/cmake
# （python harness/bench.py build kui 会先下载 / 解包到 .cache/sdk/，再用这里配置）。
find_package(KuiC 3.62 CONFIG REQUIRED)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(kui_bench WIN32 main.cpp)
target_link_libraries(kui_bench PRIVATE KuiC::Cpp)
if(MSVC)
  # 主程序是 WIN32 子系统，入口仍用 main()
  target_link_options(kui_bench PRIVATE /ENTRY:mainCRTStartup)
endif()
kui_c_copy_runtime_dlls(kui_bench)

# 页面原样取参考实现：reference/*.html + bench.css，字体取 assets/fonts（相对路径不变：web/reference、web/assets/fonts）。
# 每次构建都核对一遍（copy_if_different），改了页面或字体不必等 exe 重新链接。
set(BENCH_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../..")
add_custom_target(kui_bench_web ALL
  COMMAND ${CMAKE_COMMAND} -E make_directory "$<TARGET_FILE_DIR:kui_bench>/web/reference"
  COMMAND ${CMAKE_COMMAND} -E make_directory "$<TARGET_FILE_DIR:kui_bench>/web/assets/fonts"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${BENCH_ROOT}/reference/dashboard.html" "${BENCH_ROOT}/reference/settings.html"
          "${BENCH_ROOT}/reference/log.html" "${BENCH_ROOT}/reference/bench.css" "$<TARGET_FILE_DIR:kui_bench>/web/reference/"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${BENCH_ROOT}/assets/fonts/BenchSans-Regular.ttf" "${BENCH_ROOT}/assets/fonts/BenchSans-SemiBold.ttf"
          "${BENCH_ROOT}/assets/fonts/OFL.txt" "$<TARGET_FILE_DIR:kui_bench>/web/assets/fonts/"
  VERBATIM)
add_dependencies(kui_bench kui_bench_web)
