// 设计稿的文字：固定字号 / 行高 / 字重，单行、不换行、溢出裁切；行高用「定高的文字框 + 垂直居中」表达（与 CSS 的半行距上下均分一致）。
import QtQuick

Text {
    property real lh: 20
    property bool bold: false
    property bool alignRight: false
    height: lh
    verticalAlignment: Text.AlignVCenter
    horizontalAlignment: alignRight ? Text.AlignRight : Text.AlignLeft
    font.pixelSize: 13
    font.weight: bold ? Font.DemiBold : Font.Normal
    wrapMode: Text.NoWrap
    textFormat: Text.PlainText
    clip: true
}
