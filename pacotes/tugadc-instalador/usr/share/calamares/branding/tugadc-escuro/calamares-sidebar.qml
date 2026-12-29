/* Barra lateral do instalador da TUGADC */
import QtQuick
import io.calamares.ui 1.0
import io.calamares.core 1.0
import "cores.js" as C

Rectangle {
    id: barra
    width: 236; height: 700
    color: C.barra

    FontLoader { id: exo; source: "Exo2-Bold.ttf" }

    Image { id: logo; source: "logo.svg"; width: 92; height: 92; sourceSize: Qt.size(276, 276); mipmap: true
        anchors { top: parent.top; topMargin: 28; horizontalCenter: parent.horizontalCenter } }
    Row {
        id: nome; anchors { top: logo.bottom; topMargin: 10; horizontalCenter: parent.horizontalCenter }
        Text { text: "TUGA"; color: C.barraTuga; font.family: exo.name; font.bold: true; font.pixelSize: 25 }
        Text { text: "DC"; color: C.barraDc; font.family: exo.name; font.bold: true; font.pixelSize: 25 }
    }

    Column {
        id: passos
        anchors { top: nome.bottom; topMargin: 30; left: parent.left; right: parent.right; leftMargin: 14; rightMargin: 14 }
        spacing: 4
        // ao mudar de idioma o Calamares não avisa a lista: volta-se a carregar
        Connections {
            target: ViewManager
            function onNextLabelChanged() { lista.model = null; lista.model = ViewManager; aviso.vez++ }
        }
        Repeater {
            id: lista
            model: ViewManager
            Rectangle {
                readonly property bool atual: index === ViewManager.currentStepIndex
                readonly property bool feito: index < ViewManager.currentStepIndex
                width: passos.width; height: 40; radius: 8
                color: atual ? C.ouro : "transparent"
                Rectangle {
                    id: bola; anchors { left: parent.left; leftMargin: 11; verticalCenter: parent.verticalCenter }
                    width: 22; height: 22; radius: 11
                    color: atual ? C.sobreOuro : "transparent"
                    border.color: atual ? C.sobreOuro : feito ? C.barraDc : C.barraApagado; border.width: 1.5
                    Text { visible: !feito; anchors.centerIn: parent; text: index + 1; font.pixelSize: 12; font.bold: true
                           color: atual ? C.ouro : C.barraTexto }
                    Image { visible: feito; anchors.centerIn: parent; width: 14; height: 14; sourceSize: Qt.size(42, 42); source: "icones/check-barra.svg" }
                }
                Text { anchors { left: bola.right; leftMargin: 11; right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                       text: display; elide: Text.ElideRight; font.pixelSize: 14; font.bold: atual
                       color: atual ? C.sobreOuro : C.barraTexto }
            }
        }
    }
    // no passo dos discos: o GRUB pede a frase-chave antes de haver teclado português
    Text {
        id: aviso
        property int vez: 0
        visible: ViewManager.currentStepIndex === 3
        anchors { bottom: versao.top; bottomMargin: 14; left: parent.left; right: parent.right; leftMargin: 18; rightMargin: 18 }
        wrapMode: Text.WordWrap; color: C.barraTexto; font.pixelSize: 12
        text: vez >= 0 ? qsTr("Se encriptares o disco, usa só letras sem acentos e números na frase-chave: o menu de arranque pede-a com o teclado americano.") : ""
    }
    Text {
        id: versao
        anchors { bottom: parent.bottom; bottomMargin: 18; horizontalCenter: parent.horizontalCenter }
        text: "TUGADC " + Branding.string(Branding.Version); color: C.barraTexto; font.pixelSize: 12
    }
    Rectangle { anchors.right: parent.right; width: 1; height: parent.height; color: C.barraLinha }
}
