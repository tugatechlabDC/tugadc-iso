// TUGADC - animacao de entrada enquanto o Plasma carrega
import QtQuick

Rectangle {
    id: root
    color: "#090807"

    // o ksplash vai aumentando este valor (1 a 6) a medida que os servicos carregam
    property int stage: 0
    readonly property real u: Math.max(0.6, height / 1080)

    readonly property var textos: ({
        "pt": "A preparar o teu ambiente de trabalho",
        "en": "Getting your desktop ready",
        "es": "Preparando tu escritorio",
        "fr": "Préparation de votre bureau",
        "de": "Arbeitsfläche wird vorbereitet",
        "it": "Preparazione del desktop"
    })

    onStageChanged: if (stage >= 5) saida.start()

    Item {
        id: conteudo
        anchors.fill: parent

        // brilho dourado atras do simbolo
        Rectangle {
            id: brilho
            anchors.centerIn: simbolo
            width: simbolo.width * 1.5
            height: width
            radius: width / 2
            opacity: 0
            color: "transparent"
            border.color: "#E3B654"
            border.width: Math.max(1, 2 * root.u)
            scale: 0.5
        }

        Item {
            id: simbolo
            width: Math.round(320 * root.u)
            height: width
            x: Math.round((parent.width - width) / 2)
            y: Math.round(parent.height * 0.40 - height / 2)

            Image {
                id: letraD
                anchors.fill: parent
                source: "imagens/d.png"
                sourceSize: Qt.size(600, 600)
                smooth: true
                mipmap: true
                opacity: 0
                transform: Translate { id: moverD; x: -90 * root.u }
            }
            Image {
                id: letraC
                anchors.fill: parent
                source: "imagens/c.png"
                smooth: true
                mipmap: true
                opacity: 0
                rotation: -200
            }
            Item {
                id: esfera
                x: simbolo.width * 0.24
                y: simbolo.height * 0.24
                width: simbolo.width * 0.52
                height: width
                opacity: 0
                scale: 0.3
                AnimatedSprite {
                    anchors.fill: parent
                    source: "imagens/esfera.png"
                    frameCount: 36
                    frameWidth: 312
                    frameHeight: 312
                    frameDuration: 40
                    interpolate: false
                    running: true
                    loops: AnimatedSprite.Infinite
                }
            }
        }

        Image {
            id: nome
            anchors.horizontalCenter: parent.horizontalCenter
            y: simbolo.y + simbolo.height + 40 * root.u
            width: 290 * root.u
            fillMode: Image.PreserveAspectFit
            source: "imagens/nome.png"
            smooth: true
            mipmap: true
            opacity: 0
            transform: Translate { id: moverNome; y: 18 * root.u }
        }

        Rectangle {
            id: trilho
            anchors.horizontalCenter: parent.horizontalCenter
            y: simbolo.y + simbolo.height + 136 * root.u
            width: 340 * root.u
            height: Math.max(3, 4 * root.u)
            radius: height / 2
            color: "#24F6EBD0"
            opacity: 0
            Rectangle {
                height: parent.height
                radius: parent.radius
                color: "#E3B654"
                width: parent.width * Math.min(1, Math.max(0.04, root.stage / 5))
                Behavior on width { NumberAnimation { duration: 500; easing.type: Easing.OutCubic } }
            }
        }

        Text {
            id: legenda
            anchors.horizontalCenter: parent.horizontalCenter
            y: trilho.y + 24 * root.u
            text: root.textos[Qt.locale().name.substring(0, 2)] || root.textos["en"]
            color: "#B9AC8F"
            opacity: 0
            font.family: "Exo 2"
            font.pixelSize: Math.round(18 * root.u)
        }
    }

    ParallelAnimation {
        id: entrada
        running: true
        NumberAnimation { target: letraD; property: "opacity"; to: 1; duration: 350 }
        NumberAnimation { target: moverD; property: "x"; to: 0; duration: 600; easing.type: Easing.OutCubic }
        SequentialAnimation {
            PauseAnimation { duration: 150 }
            ParallelAnimation {
                NumberAnimation { target: letraC; property: "opacity"; to: 1; duration: 300 }
                NumberAnimation { target: letraC; property: "rotation"; to: 0; duration: 750; easing.type: Easing.OutCubic }
            }
        }
        SequentialAnimation {
            PauseAnimation { duration: 400 }
            ParallelAnimation {
                NumberAnimation { target: esfera; property: "opacity"; to: 1; duration: 300 }
                NumberAnimation { target: esfera; property: "scale"; to: 1; duration: 550; easing.type: Easing.OutBack }
            }
        }
        SequentialAnimation {
            PauseAnimation { duration: 800 }
            ParallelAnimation {
                NumberAnimation { target: brilho; property: "scale"; to: 1.6; duration: 900; easing.type: Easing.OutCubic }
                SequentialAnimation {
                    NumberAnimation { target: brilho; property: "opacity"; to: 0.55; duration: 150 }
                    NumberAnimation { target: brilho; property: "opacity"; to: 0; duration: 750 }
                }
                NumberAnimation { target: nome; property: "opacity"; to: 1; duration: 400 }
                NumberAnimation { target: moverNome; property: "y"; to: 0; duration: 500; easing.type: Easing.OutCubic }
                NumberAnimation { targets: [trilho, legenda]; property: "opacity"; to: 1; duration: 500 }
            }
        }
    }

    NumberAnimation {
        id: saida
        target: conteudo
        property: "opacity"
        to: 0
        duration: 450
        easing.type: Easing.InOutQuad
    }
}
