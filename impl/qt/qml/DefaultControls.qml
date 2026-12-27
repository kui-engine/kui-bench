// 设置屏的控件（主实现）：平台默认样式的官方 Qt Quick Controls，不改外观；只给位置、宽度和字号。
// 官方控件有自己的内部尺寸（开关、滑块的手柄），所以只对齐到设计稿里控件占的那一格的中心 / 右边，不缩放。
import QtQuick
import QtQuick.Controls

Item {
    required property SettingsState st
    required property real dy

    TextField {
        x: 24; y: 98; width: 592; height: 36
        font.pixelSize: 14
        text: st.nameText
        onTextEdited: st.nameText = text
    }
    TextField {
        x: 24; y: 180; width: 592; height: 36
        font.pixelSize: 14
        text: st.email
        onTextEdited: st.email = text
    }
    ComboBox {
        x: 24; y: 296 + dy; width: 280; height: 36
        font.pixelSize: 14
        model: ["简体中文", "English"]
        currentIndex: st.lang
        onActivated: st.lang = currentIndex
    }
    Switch {
        id: sw
        x: 616 - width; y: 352 + dy + (24 - height) / 2
        checked: st.autoUpdate
        onToggled: st.autoUpdate = checked
    }
    Slider {
        id: sl
        x: 24; y: 428 + dy + (18 - height) / 2; width: 592
        from: 0; to: 100
        value: st.interval
        onMoved: st.interval = Math.round(value)
    }
    Button {
        x: 24; y: 466 + dy; width: 96; height: 36
        text: "保存"
        font.pixelSize: 14
        font.weight: Font.DemiBold
        highlighted: true
    }
    Button {
        x: 132; y: 466 + dy; width: 96; height: 36
        text: "取消"
        font.pixelSize: 14
        font.weight: Font.DemiBold
    }
}
