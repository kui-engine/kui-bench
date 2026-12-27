// ③ 日志流（spec/SPEC.md §3.4）：C++ 的 QTimer 每 --log-interval ms 向模型追加一行，ListView 自动滚到底，超过 --log-max 就删最早的一行。
import QtQuick
import QtQuick.Controls

Rectangle {
    width: 1012; height: 696; radius: 8
    color: Pal.logBg

    Rectangle {
        width: 1012; height: 36
        topLeftRadius: 8; topRightRadius: 8
        color: Pal.logHeadBg
        Txt { x: 12; width: 300; lh: 36; text: "实时日志"; bold: true; color: Pal.logHeadFg }
        Txt { x: 700; width: 300; lh: 36; text: Bench.logCount; alignRight: true; color: Pal.logCountFg }
    }

    ListView {
        id: list
        y: 36; width: 1012; height: 660
        clip: true
        topMargin: 6; bottomMargin: 6; leftMargin: 12; rightMargin: 12
        model: Bench.log
        delegate: Item {
            id: line
            required property string time
            required property string level
            required property string message
            width: 988; height: 20
            Txt { width: 104; lh: 20; text: line.time; color: Pal.logTime }
            Txt {
                x: 104; width: 56; lh: 20; text: line.level; bold: true
                color: line.level === "INFO" ? Pal.lvInfo : (line.level === "DEBUG" ? Pal.lvDebug : (line.level === "WARN" ? Pal.lvWarn : Pal.lvError))
            }
            Txt { x: 160; width: 828; lh: 20; text: line.message; color: Pal.logMsg }
        }
        ScrollBar.vertical: ScrollBar {}
        Component.onCompleted: positionViewAtEnd()
        Connections {
            target: Bench
            function onLogAppended() { list.positionViewAtEnd() }
        }
    }
}
