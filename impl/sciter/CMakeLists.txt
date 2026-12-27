cmake_minimum_required(VERSION 3.20)
project(kui_bench_sciter CXX)

# Sciter.JS SDK v6.0.5.9：-DSCITER_SDK=<SDK 根目录>（python harness/bench.py build sciter 会先取 SDK 到 .cache/sdk/，再用这里配置）。
# 宿主按官方 demos/gsciter 的写法：sciter-x-window.hpp 的 sciter::window + include/sciter-main.cpp 提供入口，sciter.dll 运行时由 sciter-x-api.h 动态加载。
if(NOT SCITER_SDK)
  message(FATAL_ERROR "需要 -DSCITER_SDK=<Sciter.JS SDK 根目录>")
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(sciter_bench WIN32 main.cpp "${SCITER_SDK}/include/sciter-main.cpp")
target_include_directories(sciter_bench PRIVATE "${SCITER_SDK}/include")
target_compile_definitions(sciter_bench PRIVATE UNICODE _UNICODE WIN32_LEAN_AND_MEAN NOMINMAX)
if(MSVC)
  target_compile_options(sciter_bench PRIVATE /utf-8 /EHsc /W3)
  # 官方入口是 wmain；WIN32 子系统
  target_link_options(sciter_bench PRIVATE /ENTRY:wmainCRTStartup)
endif()

# 页面（web/）、字体（assets/fonts/，bench.css 用 ../assets/fonts/ 引用）与引擎 sciter.dll 放到程序旁边
set(BENCH_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../..")
add_custom_target(sciter_bench_web ALL
  COMMAND ${CMAKE_COMMAND} -E make_directory "$<TARGET_FILE_DIR:sciter_bench>/web" "$<TARGET_FILE_DIR:sciter_bench>/assets/fonts"
  COMMAND ${CMAKE_COMMAND} -E copy_directory "${CMAKE_CURRENT_SOURCE_DIR}/web" "$<TARGET_FILE_DIR:sciter_bench>/web"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${BENCH_ROOT}/assets/fonts/BenchSans-Regular.ttf" "${BENCH_ROOT}/assets/fonts/BenchSans-SemiBold.ttf"
          "${BENCH_ROOT}/assets/fonts/OFL.txt" "$<TARGET_FILE_DIR:sciter_bench>/assets/fonts/"
  COMMAND ${CMAKE_COMMAND} -E copy_if_different "${SCITER_SDK}/bin/windows/x64/sciter.dll" "$<TARGET_FILE_DIR:sciter_bench>/"
  VERBATIM)
add_dependencies(sciter_bench sciter_bench_web)
