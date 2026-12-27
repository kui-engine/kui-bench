// 三个屏共用的框架：顶栏（含两个测量标记）、侧栏、主区（内容区 [244, 80, 1012, 696]）。尺寸全按设计稿写死（spec/SPEC.md §3.1）。
import QtQuick

Item {
    id: root
    property int active: 0
    default property alias content: area.data

    Rectangle {
        x: 0; y: 0; width: 1280; height: 56
        color: Pal.topbarBg
        Txt { x: 20; y: 16; width: 400; lh: 24; text: "Bench 控制台"; font.pixelSize: 18; bold: true; color: Pal.topbarFg }
        // 更新标记：就绪后偶数次 #2979FF、奇数次 #FF9100，与「更新 1000 格」在同一批修改里换色
        Rectangle { x: 1220; y: 20; width: 16; height: 16; color: Bench.updateOdd ? Pal.markerOdd : Pal.markerEven }
        // 首帧标记：内容与这个项在同一帧里出现，所以第一帧起就是就绪色
        Rectangle { x: 1244; y: 20; width: 16; height: 16; color: Pal.markerReady }
    }

    Rectangle {
        x: 0; y: 56; width: 220; height: 744
        color: Pal.sidebarBg
        Repeater {
            model: ["仪表盘", "设置", "日志", "报表", "帮助"]
            Rectangle {
                id: nav
                required property int index
                required property string modelData
                x: 12; y: 16 + 44 * index; width: 196; height: 40; radius: 8
                color: index === root.active ? Pal.navActiveBg : "transparent"
                Txt {
                    x: 16; width: 170; lh: 20; anchors.verticalCenter: parent.verticalCenter
                    font.pixelSize: 14
                    bold: nav.index === root.active
                    text: nav.modelData
                    color: nav.index === root.active ? Pal.navActiveFg : Pal.navFg
                }
            }
        }
    }

    Item { id: area; x: 244; y: 80; width: 1012; height: 696 }
}
