// 主窗口：客户区 1280 × 800，不可改大小，标题 Bench；三个屏按 --screen 只实例化一个。
import QtQuick
import QtQuick.Controls

ApplicationWindow {
    id: window
    width: 1280
    height: 800
    minimumWidth: 1280
    maximumWidth: 1280
    minimumHeight: 800
    maximumHeight: 800
    visible: false   // 由 C++ 接好首帧信号后再 show()（否则简单的屏会在连接前就出完第一帧）
    title: "Bench"
    color: Pal.mainBg

    Shell {
        anchors.fill: parent
        active: Bench.screen === "settings" ? 1 : (Bench.screen === "log" ? 2 : 0)

        Loader {
            anchors.fill: parent
            sourceComponent: Bench.screen === "settings" ? settingsScreen : (Bench.screen === "log" ? logScreen : dashboardScreen)
        }
    }

    Component { id: dashboardScreen; Dashboard {} }
    Component { id: settingsScreen; SettingsScreen {} }
    Component { id: logScreen; LogScreen {} }
}
