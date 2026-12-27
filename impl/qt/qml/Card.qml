// 统计卡：241 × 96，圆角 12，内边距 16；标签 13 / 行高 20，数值上间距 8、26 / 600 / 行高 32。
import QtQuick

Rectangle {
    property string label
    property string value
    width: 241; height: 96; radius: 12
    Txt { x: 16; y: 16; width: 209; lh: 20; text: parent.label; color: Pal.cardLabel }
    Txt { x: 16; y: 44; width: 209; lh: 32; text: parent.value; font.pixelSize: 26; bold: true; color: Pal.cardValue }
}
