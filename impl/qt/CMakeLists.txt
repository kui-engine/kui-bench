cmake_minimum_required(VERSION 3.16)

# 结构照 Qt Creator 21.0.1 自带的「Qt Quick Application」CMake 模板（qt_standard_project_setup + qt_add_executable + qt_add_qml_module），
# 加：C++ 类型（bench.h 里的模型与单例，QML_ELEMENT / QML_SINGLETON）、Pal 单例（Palette 与 QtQuick 自带的 Palette 类型重名）、字体拷贝。
project(bench VERSION 0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Qt6 REQUIRED COMPONENTS Quick QuickControls2)

qt_standard_project_setup(REQUIRES 6.8)

qt_add_executable(bench
    main.cpp
)

set_source_files_properties(qml/Pal.qml PROPERTIES QT_QML_SINGLETON_TYPE TRUE)

qt_add_qml_module(bench
    URI BenchApp
    VERSION 1.0
    QML_FILES
        qml/Main.qml
        qml/Shell.qml
        qml/Txt.qml
        qml/Card.qml
        qml/TableRow.qml
        qml/Dashboard.qml
        qml/LogScreen.qml
        qml/SettingsScreen.qml
        qml/SettingsState.qml
        qml/DefaultControls.qml
        qml/DesignControls.qml
        qml/Pal.qml
    SOURCES
        bench.h
        data.h
)

set_target_properties(bench PROPERTIES
    WIN32_EXECUTABLE TRUE
)

target_link_libraries(bench
    PRIVATE Qt6::Quick Qt6::QuickControls2
)

# 字体：同一份 assets/fonts/BenchSans-*.ttf（仓库根，由构建脚本经 BENCH_FONTS_DIR 传入，不在本目录再放一份），拷到 exe 旁
if(BENCH_FONTS_DIR)
    add_custom_command(TARGET bench POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E make_directory $<TARGET_FILE_DIR:bench>/assets/fonts
        COMMAND ${CMAKE_COMMAND} -E copy ${BENCH_FONTS_DIR}/BenchSans-Regular.ttf ${BENCH_FONTS_DIR}/BenchSans-SemiBold.ttf
                $<TARGET_FILE_DIR:bench>/assets/fonts)
endif()

install(TARGETS bench
    BUNDLE DESTINATION .
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)
