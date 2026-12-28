import QtQuick

// botao com icone desenhado em Canvas e texto por baixo ou ao lado
Item {
    id: b
    property string icone: ""
    property string texto: ""
    property color cor: "white"
    property color destaque: "gold"
    property real u: 1
    signal clicado()

    width: linha.width + 24 * u
    height: 44 * u
    activeFocusOnTab: visible
    Accessible.role: Accessible.Button
    Accessible.name: texto
    Accessible.onPressAction: b.clicado()
    Keys.onReturnPressed: clicado()
    Keys.onEnterPressed: clicado()
    Keys.onSpacePressed: clicado()

    Rectangle {
        anchors.fill: parent
        radius: 10 * b.u
        color: b.destaque
        opacity: rato.pressed ? 0.28 : (rato.containsMouse ? 0.16 : 0)
    }
    Rectangle {
        anchors.fill: parent
        radius: 10 * b.u
        color: "transparent"
        border.color: b.destaque
        border.width: Math.max(1, 2 * b.u)
        visible: b.activeFocus
    }
    Row {
        id: linha
        anchors.centerIn: parent
        spacing: 10 * b.u
        Canvas {
            id: tela
            width: 20 * b.u
            height: width
            visible: b.icone !== ""
            anchors.verticalCenter: parent.verticalCenter
            property color c: rato.containsMouse || b.activeFocus ? b.destaque : b.cor
            onCChanged: requestPaint()
            onWidthChanged: requestPaint()
            onPaint: {
                var g = getContext("2d"), s = width / 20
                g.reset(); g.scale(s, s)
                g.strokeStyle = c; g.lineWidth = 1.8; g.lineCap = "round"; g.lineJoin = "round"
                g.beginPath()
                if (b.icone === "desligar") {
                    g.moveTo(10, 2); g.lineTo(10, 9.5)
                    g.moveTo(14.6, 4.6); g.arc(10, 10.5, 7.4, -0.9, Math.PI + 0.9, false)
                } else if (b.icone === "reiniciar") {
                    g.arc(10, 10, 7, -0.6, Math.PI * 1.55, false)
                    g.moveTo(16.4, 1.8); g.lineTo(16.2, 6.4); g.lineTo(11.6, 6.1)
                } else if (b.icone === "suspender") {
                    g.moveTo(16.8, 12.2); g.arc(9.6, 10.4, 7.4, 0.25, 4.95, false)
                    g.bezierCurveTo(7.6, 8, 11.5, 13.6, 16.8, 12.2)
                } else if (b.icone === "sessao") {
                    g.rect(2, 3, 16, 11); g.moveTo(7, 17.5); g.lineTo(13, 17.5)
                } else if (b.icone === "teclado") {
                    g.rect(1.5, 5, 17, 10.5)
                    g.moveTo(5, 8.5); g.lineTo(5.1, 8.5); g.moveTo(8.4, 8.5); g.lineTo(8.5, 8.5)
                    g.moveTo(11.7, 8.5); g.lineTo(11.8, 8.5); g.moveTo(15, 8.5); g.lineTo(15.1, 8.5)
                    g.moveTo(6.5, 12.2); g.lineTo(13.5, 12.2)
                } else if (b.icone === "trocar") {
                    g.arc(10, 6.5, 3.6, 0, 6.3, false)
                    g.moveTo(3, 17.5); g.bezierCurveTo(3, 10.8, 17, 10.8, 17, 17.5)
                }
                g.stroke()
            }
        }
        Text {
            visible: b.texto !== ""
            text: b.texto
            color: tela.c
            anchors.verticalCenter: parent.verticalCenter
            font.family: "Exo 2"
            font.pixelSize: 16 * b.u
        }
    }
    MouseArea {
        id: rato
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: { b.forceActiveFocus(); b.clicado() }
    }
}
