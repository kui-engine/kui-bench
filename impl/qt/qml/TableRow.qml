// 表格的一行（高 32，下边框 1px；选中行第 3 行底色与下边框同色）。列宽 80 / 220 / 120 / 160 / 160 / 余下，每格左右内边距 16，「数值」右对齐。
import QtQuick

Rectangle {
    id: row
    required property int index
    required property string idText
    required property string name
    required property string status
    required property string region
    required property string value
    required property string time

    width: 1012
    height: 32
    color: index === 2 ? Pal.rowSelected : "transparent"

    Rectangle { y: 31; width: parent.width; height: 1; color: row.index === 2 ? Pal.rowSelected : Pal.rowLine }
    Txt { x: 16;  width: 48;  lh: 31; text: row.idText; color: Pal.rowFg }
    Txt { x: 96;  width: 188; lh: 31; text: row.name; color: Pal.rowFg }
    Txt { x: 316; width: 88;  lh: 31; text: row.status; color: Pal.rowFg }
    Txt { x: 436; width: 128; lh: 31; text: row.region; color: Pal.rowFg }
    Txt { x: 596; width: 128; lh: 31; text: row.value; color: Pal.rowFg; alignRight: true }
    Txt { x: 756; width: 240; lh: 31; text: row.time; color: Pal.rowFg }
}
