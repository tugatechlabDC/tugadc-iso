import QtQuick

// lista que abre por cima do botao que a chamou
FocusScope {
    id: l
    property var modelo
    property int atual: 0
    property string papel: "name"      // nome do campo a mostrar
    property string papelAlt: ""
    property color fundo: "black"
    property color cor: "white"
    property color destaque: "gold"
    property color corDestaque: "black"
    property real u: 1
    signal escolhido(int indice)

    function abrir() { vista.currentIndex = atual; visible = true; vista.forceActiveFocus() }

    visible: false
    z: 50
    width: 300 * u
    height: Math.min(vista.contentHeight, 320 * u) + 16 * u

    Rectangle {
        anchors.fill: parent
        radius: 12 * l.u
        color: l.fundo
        border.color: l.destaque
        border.width: 1
    }
    ListView {
        id: vista
        anchors.fill: parent
        anchors.margins: 8 * l.u
        clip: true
        focus: true
        model: l.modelo
        boundsBehavior: Flickable.StopAtBounds
        Keys.onReturnPressed: { l.escolhido(currentIndex); l.visible = false }
        Keys.onEnterPressed: { l.escolhido(currentIndex); l.visible = false }
        Keys.onEscapePressed: l.visible = false
        onActiveFocusChanged: if (!activeFocus) l.visible = false
        delegate: Rectangle {
            required property int index
            required property var model
            width: ListView.view.width
            height: 42 * l.u
            radius: 8 * l.u
            color: ListView.isCurrentItem ? l.destaque : "transparent"
            Text {
                anchors.verticalCenter: parent.verticalCenter
                x: 12 * l.u
                width: parent.width - 24 * l.u
                elide: Text.ElideRight
                textFormat: Text.PlainText
                text: (parent.model[l.papel] || (l.papelAlt !== "" ? parent.model[l.papelAlt] : "")) || ""
                color: parent.ListView.isCurrentItem ? l.corDestaque : l.cor
                font.family: "Exo 2"
                font.pixelSize: 16 * l.u
            }
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                onEntered: parent.ListView.view.currentIndex = parent.index
                onClicked: { l.escolhido(parent.index); l.visible = false }
            }
        }
    }
}
