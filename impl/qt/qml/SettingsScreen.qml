// ② 设置表单（spec/SPEC.md §3.3）：面板 640 × 526（邮箱合格时提示条隐藏，面板矮 34），内边距 24。
// 主实现：平台默认样式的官方 Qt Quick Controls（TextField、ComboBox、Switch、Slider、Button），位置与宽度按设计稿给，外观是样式自己的。
// 对照（--skin design）：Basic 样式 + 按官方「自定义控件」写法覆盖 background / contentItem / indicator / handle，贴设计稿外观。
import QtQuick

Item {
    // 外层 Item 吃掉 Loader 的拉伸，面板自己按设计稿的 640 × 526 定尺寸
    Rectangle {
        id: panel
        SettingsState { id: sst }

        // 邮箱合格时提示条（6 + 28）不占位，其后的字段整体上移 34
        readonly property real dy: sst.valid ? -34 : 0

        width: 640
        height: 526 + dy
        radius: 12
        color: Pal.panelBg

        Txt { x: 24; y: 24; width: 592; lh: 28; text: "偏好设置"; font.pixelSize: 20; bold: true; color: Pal.titleFg }

        Txt { x: 24; y: 72;  width: 592; lh: 20; text: "显示名称"; bold: true; color: Pal.labelFg }
        Txt { x: 24; y: 154; width: 592; lh: 20; text: "邮箱";     bold: true; color: Pal.labelFg }
        Rectangle {
            visible: !sst.valid
            x: 24; y: 222; width: 592; height: 28; radius: 6
            color: Pal.hintBg
            Txt { x: 10; width: 572; lh: 28; text: "请输入有效的邮箱地址"; font.pixelSize: 12; color: Pal.hintFg }
        }
        Txt { x: 24; y: 270 + panel.dy; width: 592; lh: 20; text: "界面语言"; bold: true; color: Pal.labelFg }
        Txt { x: 24; y: 352 + panel.dy; width: 300; lh: 24; text: "自动更新"; font.pixelSize: 14; color: Pal.titleFg }
        Txt { x: 24; y: 396 + panel.dy; width: 300; lh: 20; text: "刷新间隔"; bold: true; color: Pal.labelFg }
        Txt { x: 316; y: 396 + panel.dy; width: 300; lh: 20; text: sst.interval + " 秒"; alignRight: true; color: Pal.mutedFg }

        Loader {
            anchors.fill: parent
            sourceComponent: Bench.designSkin ? designControls : defaultControls
        }
        Component { id: defaultControls; DefaultControls { st: sst; dy: panel.dy } }
        Component { id: designControls; DesignControls { st: sst; dy: panel.dy } }
    }
}
