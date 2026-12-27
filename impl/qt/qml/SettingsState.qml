// 设置屏的状态（两套控件共用）。
import QtQuick

QtObject {
    property string nameText: "Ada Lovelace"
    property string email: "ada@example"
    property int lang: 0
    property bool autoUpdate: true
    property int interval: 50
    // 与参考实现相同：^[^@\s]+@[^@\s]+\.[^@\s]+$
    readonly property bool valid: /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)
}
