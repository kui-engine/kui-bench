// 设置屏的控件（对照组 --skin design）：Basic 样式（官方设计成可自定义的样式）+ 官方「自定义控件」写法：
// 逐个覆盖 background / contentItem / indicator / handle，贴设计稿外观。不是主实现，只用来回答「Qt Quick Controls 能不能还原这份设计稿」。
import QtQuick
import QtQuick.Controls.Basic

Item {
    required property SettingsState st
    required property real dy

    TextField {
        x: 24; y: 98; width: 592; height: 36
        leftPadding: 12; rightPadding: 12; topPadding: 0; bottomPadding: 0
        verticalAlignment: TextInput.AlignVCenter
        font.pixelSize: 14
        color: Pal.inputFg
        text: st.nameText
        onTextEdited: st.nameText = text
        background: Rectangle { radius: 8; color: Pal.inputBg; border.width: 1; border.color: Pal.inputBorder }
    }
    TextField {
        x: 24; y: 180; width: 592; height: 36
        leftPadding: 12; rightPadding: 12; topPadding: 0; bottomPadding: 0
        verticalAlignment: TextInput.AlignVCenter
        font.pixelSize: 14
        color: Pal.inputFg
        text: st.email
        onTextEdited: st.email = text
        background: Rectangle {
            radius: 8
            color: st.valid ? Pal.inputBg : Pal.invalidBg
            border.width: 1
            border.color: st.valid ? Pal.inputBorder : Pal.invalidBorder
        }
    }
    ComboBox {
        id: combo
        x: 24; y: 296 + dy; width: 280; height: 36
        model: ["简体中文", "English"]
        currentIndex: st.lang
        onActivated: st.lang = currentIndex
        font.pixelSize: 14
        background: Rectangle { radius: 8; color: Pal.selectBg; border.width: 1; border.color: Pal.selectBorder }
        contentItem: Text {
            leftPadding: 12; rightPadding: 32
            text: combo.displayText
            font: combo.font
            color: Pal.selectFg
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        indicator: Text {
            x: combo.width - width - 12; y: (combo.height - height) / 2
            text: "▼"
            font.pixelSize: 12
            color: Pal.selectFg
        }
    }
    Switch {
        id: sw
        x: 572; y: 352 + dy; width: 44; height: 24
        padding: 0
        checked: st.autoUpdate
        onToggled: st.autoUpdate = checked
        indicator: Rectangle {
            width: 44; height: 24; radius: 12
            color: sw.checked ? Pal.switchOn : Pal.switchOff
            Rectangle { x: sw.checked ? 24 : 4; y: 4; width: 16; height: 16; radius: 8; color: Pal.knob }
        }
        contentItem: Item {}
    }
    Slider {
        id: sl
        x: 24; y: 428 + dy; width: 592; height: 18
        padding: 0
        from: 0; to: 100
        value: st.interval
        onMoved: st.interval = Math.round(value)
        background: Rectangle {
            y: 6; width: sl.width; height: 6; radius: 3
            color: Pal.sliderTrack
            Rectangle { width: sl.visualPosition * parent.width; height: parent.height; radius: 3; color: Pal.sliderFill }
        }
        // 设计稿的拇指中心在 0..592 的整段上移动（Qt 默认是手柄整体在轨道内：中心在 9..583）
        handle: Rectangle {
            x: sl.visualPosition * sl.width - width / 2; y: 0; width: 18; height: 18; radius: 9
            color: Pal.sliderThumb
        }
    }
    Button {
        id: save
        x: 24; y: 466 + dy; width: 96; height: 36
        padding: 0
        text: "保存"
        font.pixelSize: 14; font.weight: Font.DemiBold
        background: Rectangle { radius: 8; color: Pal.primaryBg }
        contentItem: Text { text: save.text; font: save.font; color: Pal.primaryFg; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
    Button {
        id: cancel
        x: 132; y: 466 + dy; width: 96; height: 36
        padding: 0
        text: "取消"
        font.pixelSize: 14; font.weight: Font.DemiBold
        background: Rectangle { radius: 8; color: Pal.secondaryBg }
        contentItem: Text { text: cancel.text; font: cancel.font; color: Pal.secondaryFg; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
    }
}
