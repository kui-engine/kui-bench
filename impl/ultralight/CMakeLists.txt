cmake_minimum_required(VERSION 3.20)
project(kui_bench_ultralight CXX)

# Ultralight SDK 2.0.0-beta.3（Free 档）：-DCMAKE_PREFIX_PATH=<SDK 根目录>（python harness/bench.py build ultralight 会先取 SDK 到
# <BENCH_UL_HOME>/sdk，默认 .cache/tools/ultralight/sdk，再用这里配置）。官方 CMake 包：find_package(Ultralight) + Ultralight::AppCore +
# ultralight_copy_runtime_files()（把运行库复制到 exe 旁、resources 放进 assets/resources）。
find_package(Ultralight REQUIRED)

set(CMAKE_CXX_STANDARD 20)               # 官方 README：需要 C++20 编译器
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(bench WIN32 main.cpp)
target_link_libraries(bench PRIVATE Ultralight::AppCore)
target_compile_definitions(bench PRIVATE UNICODE _UNICODE WIN32_LEAN_AND_MEAN NOMINMAX _CRT_SECURE_NO_WARNINGS)
target_link_libraries(bench PRIVATE shell32)
if(MSVC)
  target_compile_options(bench PRIVATE /utf-8 /EHsc /W3)
  # WIN32 子系统，入口仍用 main()
  target_link_options(bench PRIVATE /ENTRY:mainCRTStartup)
endif()
ultralight_copy_runtime_files(bench)

# 页面（web/，impl/web 原样）与字体（assets/fonts/，bench.css 用 ../assets/fonts/ 引用）放进 Ultralight 的文件系统根 assets/ 下：
# 页面地址 file:///web/dashboard.html，字体 file:///assets/fonts/…（即 <exe>/assets/web、<exe>/assets/assets/fonts）。
set(BENCH_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../..")
add_custom_target(bench_web ALL
  COMMAND ${CMAKE_COMMAND} -E make_directory "$<TARGET_FILE_DIR:bench>/assets/web" "$<TARGET_FILE_DIR:bench>/assets/assets/fonts"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${BENCH_ROOT}/impl/web/bench.css" "${BENCH_ROOT}/impl/web/bench.js" "${BENCH_ROOT}/impl/web/host.js"
          "${BENCH_ROOT}/impl/web/dashboard.html" "${BENCH_ROOT}/impl/web/settings.html" "${BENCH_ROOT}/impl/web/log.html"
          "$<TARGET_FILE_DIR:bench>/assets/web/"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${BENCH_ROOT}/assets/fonts/BenchSans-Regular.ttf" "${BENCH_ROOT}/assets/fonts/BenchSans-SemiBold.ttf"
          "${BENCH_ROOT}/assets/fonts/OFL.txt" "$<TARGET_FILE_DIR:bench>/assets/assets/fonts/"
  VERBATIM)
add_dependencies(bench bench_web)
