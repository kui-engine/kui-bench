// ① 仪表盘（spec/SPEC.md §3.2）：四张统计卡 + 1 万行表格。
// 主实现：ListView（官方推荐的长列表视图，只为视口内的行建委托）；对照：--table-mode full → Flickable + Column + Repeater，每一行都建委托。
import QtQuick
import QtQuick.Controls

Item {
    Card { x: 0;   y: 0; color: Pal.card1; label: "运行中节点"; value: Bench.cardRunning }
    Card { x: 257; y: 0; color: Pal.card2; label: "异常节点";   value: Bench.cardFailed }
    Card { x: 514; y: 0; color: Pal.card3; label: "平均数值";   value: Bench.cardAverage }
    Card { x: 771; y: 0; color: Pal.card4; label: "最大数值";   value: Bench.cardMaximum }

    Rectangle {
        id: table
        x: 0; y: 120; width: 1012; height: 576; radius: 8
        color: Pal.tableBg

        // 表头（Qt Quick 的 clip 只裁矩形，圆角用表头自己的上两个圆角）
        Rectangle {
            width: 1012; height: 40
            topLeftRadius: 8; topRightRadius: 8
            color: Pal.tableHeadBg
            Txt { x: 16;  width: 48;  lh: 40; text: "#";        bold: true; color: Pal.tableHeadFg }
            Txt { x: 96;  width: 188; lh: 40; text: "名称";     bold: true; color: Pal.tableHeadFg }
            Txt { x: 316; width: 88;  lh: 40; text: "状态";     bold: true; color: Pal.tableHeadFg }
            Txt { x: 436; width: 128; lh: 40; text: "区域";     bold: true; color: Pal.tableHeadFg }
            Txt { x: 596; width: 128; lh: 40; text: "数值";     bold: true; color: Pal.tableHeadFg; alignRight: true }
            Txt { x: 756; width: 240; lh: 40; text: "更新时间"; bold: true; color: Pal.tableHeadFg }
        }

        Loader {
            id: body
            y: 40; width: 1012; height: 536
            sourceComponent: Bench.fullTable ? fullBody : lazyBody
        }

        // 给 C++ 的 --probe-layout 读：表体总高与视口高
        Item {
            objectName: "tableView"
            readonly property real contentHeight: body.item ? body.item.contentHeight : 0
            width: 1012; height: 536
        }
    }

    Component {
        id: lazyBody
        ListView {
            clip: true
            model: Bench.table
            delegate: TableRow {}
            ScrollBar.vertical: ScrollBar {}
        }
    }

    Component {
        id: fullBody
        Flickable {
            clip: true
            contentWidth: 1012
            contentHeight: col.height
            ScrollBar.vertical: ScrollBar {}
            Column {
                id: col
                Repeater { model: Bench.table; delegate: TableRow {} }
            }
        }
    }
}
