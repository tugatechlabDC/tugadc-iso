// TUGADC - inicio de sessao (SDDM, Qt 6). So usa QtQuick, sem pecas do Plasma.
import QtQuick

FocusScope {
    id: root
    width: 1920
    height: 1080
    focus: true

    readonly property bool escuro: config.modo !== "claro"
    readonly property real u: Math.max(0.6, height / 1080)
    readonly property color cTexto: escuro ? "#F6EBD0" : "#14110D"
    readonly property color cSuave: escuro ? "#CDBF9F" : "#5A4F39"
    readonly property color cOuro: escuro ? "#E3B654" : "#8F5C0F"
    readonly property color cSobreOuro: escuro ? "#14110D" : "#FFFFFF"
    readonly property color cCampo: escuro ? "#CC14110D" : "#F2FFFDF7"
    readonly property color cLista: escuro ? "#171411" : "#FFFDF7"
    readonly property color cErro: escuro ? "#FF9A8A" : "#A01F17"

    readonly property var idiomas: ({
        "pt": { senha: "Palavra-passe", utilizador: "Nome de utilizador", entrar: "Entrar", erro: "Palavra-passe errada. Tenta outra vez.", caps: "Caps Lock ligado", susp: "Suspender", rein: "Reiniciar", desl: "Desligar", outro: "Trocar utilizador", aentrar: "A entrar…" },
        "en": { senha: "Password", utilizador: "User name", entrar: "Log in", erro: "Wrong password. Try again.", caps: "Caps Lock is on", susp: "Sleep", rein: "Restart", desl: "Shut down", outro: "Switch user", aentrar: "Logging in…" },
        "es": { senha: "Contraseña", utilizador: "Nombre de usuario", entrar: "Entrar", erro: "Contraseña incorrecta. Inténtalo de nuevo.", caps: "Bloq Mayús activado", susp: "Suspender", rein: "Reiniciar", desl: "Apagar", outro: "Cambiar usuario", aentrar: "Iniciando sesión…" },
        "fr": { senha: "Mot de passe", utilizador: "Nom d’utilisateur", entrar: "Se connecter", erro: "Mot de passe incorrect. Réessayez.", caps: "Verr. Maj activé", susp: "Mettre en veille", rein: "Redémarrer", desl: "Éteindre", outro: "Changer d’utilisateur", aentrar: "Connexion…" },
        "de": { senha: "Passwort", utilizador: "Benutzername", entrar: "Anmelden", erro: "Falsches Passwort. Bitte erneut versuchen.", caps: "Feststelltaste aktiv", susp: "Standby", rein: "Neu starten", desl: "Herunterfahren", outro: "Benutzer wechseln", aentrar: "Anmeldung…" },
        "it": { senha: "Password", utilizador: "Nome utente", entrar: "Accedi", erro: "Password errata. Riprova.", caps: "Bloc Maiusc attivo", susp: "Sospendi", rein: "Riavvia", desl: "Spegni", outro: "Cambia utente", aentrar: "Accesso…" }
    })
    readonly property var t: idiomas[Qt.locale().name.substring(0, 2)] || idiomas["en"]

    property int sessao: Math.max(0, sessionModel.lastIndex)
    property int utilizador: Math.max(0, userModel.lastIndex)
    readonly property var pessoa: utilizadores.count > utilizador ? utilizadores.itemAt(utilizador) : null
    // sem lista de utilizadores (ex.: contas de rede) pede-se o nome
    readonly property bool escreverNome: utilizadores.count === 0
    property bool aEntrar: false

    function entrar() {
        if (aEntrar) return
        var nome = escreverNome ? campoNome.text : (pessoa ? pessoa.conta : "")
        if (nome === "") { campoNome.forceActiveFocus(); return }
        aviso.text = ""
        aEntrar = true
        sddm.login(nome, senha.text, sessao)
    }

    Repeater {
        id: utilizadores
        model: userModel
        delegate: Item {
            required property var model
            readonly property string conta: model.name || ""
            readonly property string nome: model.realName || model.name || ""
            readonly property string foto: model.icon ? String(model.icon) : ""
        }
    }
    Repeater {
        id: sessoes
        model: sessionModel
        delegate: Item {
            required property var model
            readonly property string nome: model.name || ""
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.aEntrar = false
            senha.text = ""
            aviso.text = root.t.erro
            senha.forceActiveFocus()
            abanar.restart()
        }
        function onLoginSucceeded() { cortina.opacity = 1 }
    }

    Rectangle { anchors.fill: parent; color: root.escuro ? "#090807" : "#FBF7EC" }
    Image {
        anchors.fill: parent
        source: "imagens/fundo-" + (root.escuro ? "escuro" : "claro") + ".jpg"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false
    }

    Image {
        x: 120 * root.u
        y: 64 * root.u
        height: 56 * root.u
        fillMode: Image.PreserveAspectFit
        source: "imagens/logo-" + (root.escuro ? "escuro" : "claro") + ".png"
        mipmap: true
    }

    // coluna da esquerda
    Item {
        id: coluna
        x: 120 * root.u
        y: 190 * root.u
        width: 400 * root.u
        height: 560 * root.u

        Text {
            id: horas
            x: -4 * root.u
            color: root.cTexto
            font.family: "Exo 2"
            font.weight: Font.DemiBold
            font.pixelSize: 116 * root.u
            lineHeight: 0.9
            property date agora: new Date()
            text: Qt.formatTime(agora, "HH:mm")
            Timer { interval: 1000; running: true; repeat: true; onTriggered: horas.agora = new Date() }
        }
        Text {
            id: data
            anchors.top: horas.bottom
            color: root.cSuave
            font.family: "Exo 2"
            font.pixelSize: 24 * root.u
            text: horas.agora.toLocaleDateString(Qt.locale(), Qt.locale().name.substring(0, 2) === "pt" ? "dddd, d 'de' MMMM" : "dddd, d MMMM")
        }

        Row {
            id: quem
            anchors.top: data.bottom
            anchors.topMargin: 56 * root.u
            spacing: 18 * root.u
            visible: !root.escreverNome
            Canvas {
                id: retrato
                width: 72 * root.u
                height: width
                readonly property string foto: root.pessoa ? root.pessoa.foto : ""
                readonly property string inicial: root.pessoa && root.pessoa.nome !== "" ? root.pessoa.nome.charAt(0).toUpperCase() : "?"
                // o icone generico do SDDM nao interessa: mostra-se a inicial
                readonly property bool usarFoto: foto !== "" && foto.indexOf("sddm/faces/.face.icon") < 0
                onFotoChanged: { if (usarFoto) loadImage(foto); requestPaint() }
                onUsarFotoChanged: requestPaint()
                onImageLoaded: requestPaint()
                Component.onCompleted: if (usarFoto) loadImage(foto)
                Text {
                    anchors.centerIn: parent
                    visible: !retrato.usarFoto
                    text: retrato.inicial
                    color: root.cOuro
                    font.family: "Exo 2"
                    font.weight: Font.DemiBold
                    font.pixelSize: 32 * root.u
                }
                onPaint: {
                    var g = getContext("2d"), r = width / 2
                    g.reset()
                    g.beginPath(); g.arc(r, r, r - 2 * root.u, 0, 2 * Math.PI)
                    if (usarFoto && isImageLoaded(foto)) {
                        g.save(); g.clip(); g.drawImage(foto, 0, 0, width, height); g.restore()
                    } else {
                        g.fillStyle = root.cCampo; g.fill()
                    }
                    g.beginPath(); g.arc(r, r, r - 2 * root.u, 0, 2 * Math.PI)
                    g.strokeStyle = root.cOuro; g.lineWidth = 2 * root.u; g.stroke()
                }
            }
            Column {
                anchors.verticalCenter: parent.verticalCenter
                Text {
                    text: root.pessoa ? root.pessoa.nome : ""
                    textFormat: Text.PlainText
                    width: Math.min(implicitWidth, 300 * root.u)
                    elide: Text.ElideRight
                    color: root.cTexto
                    font.family: "Exo 2"
                    font.weight: Font.DemiBold
                    font.pixelSize: 26 * root.u
                }
                Botao {
                    id: trocar
                    x: -12 * root.u
                    height: 34 * root.u
                    visible: utilizadores.count > 1
                    u: root.u; cor: root.cSuave; destaque: root.cOuro
                    texto: root.t.outro
                    onClicado: listaPessoas.abrir()
                }
            }
        }

        Rectangle {
            id: caixaNome
            anchors.top: data.bottom
            anchors.topMargin: 60 * root.u
            width: parent.width
            height: 54 * root.u
            radius: 12 * root.u
            visible: root.escreverNome
            color: root.cCampo
            border.color: root.cOuro
            border.width: campoNome.activeFocus ? 2 * root.u : 1
            TextInput {
                id: campoNome
                anchors.fill: parent
                anchors.leftMargin: 18 * root.u
                anchors.rightMargin: 18 * root.u
                verticalAlignment: TextInput.AlignVCenter
                clip: true
                activeFocusOnTab: visible
                color: root.cTexto
                font.family: "Exo 2"
                font.pixelSize: 19 * root.u
                text: root.escreverNome ? userModel.lastUser : ""
                onAccepted: senha.forceActiveFocus()
                Accessible.name: root.t.utilizador
            }
            Text {
                visible: campoNome.text === ""
                x: 18 * root.u
                anchors.verticalCenter: parent.verticalCenter
                text: root.t.utilizador
                color: root.cSuave
                font: campoNome.font
            }
        }

        Rectangle {
            id: caixaSenha
            anchors.top: root.escreverNome ? caixaNome.bottom : quem.bottom
            anchors.topMargin: 22 * root.u
            width: parent.width
            height: 54 * root.u
            radius: 12 * root.u
            color: root.cCampo
            border.color: root.cOuro
            border.width: senha.activeFocus ? 2 * root.u : 1
            transform: Translate { id: abano }

            TextInput {
                id: senha
                anchors.fill: parent
                anchors.leftMargin: 18 * root.u
                anchors.rightMargin: 64 * root.u
                verticalAlignment: TextInput.AlignVCenter
                clip: true
                focus: true
                activeFocusOnTab: true
                enabled: !root.aEntrar
                echoMode: TextInput.Password
                passwordCharacter: "•"
                color: root.cTexto
                selectionColor: root.cOuro
                font.family: "Exo 2"
                font.pixelSize: 19 * root.u
                onAccepted: root.entrar()
                onTextChanged: if (text !== "") aviso.text = ""
                Accessible.name: root.t.senha
            }
            Text {
                visible: senha.text === ""
                x: 18 * root.u
                anchors.verticalCenter: parent.verticalCenter
                text: root.aEntrar ? root.t.aentrar : root.t.senha
                color: root.cSuave
                font.family: "Exo 2"
                font.pixelSize: 19 * root.u
            }
            Rectangle {
                id: seta
                anchors.right: parent.right
                anchors.rightMargin: 5 * root.u
                anchors.verticalCenter: parent.verticalCenter
                width: 44 * root.u
                height: width
                radius: 9 * root.u
                color: root.cOuro
                opacity: root.aEntrar ? 0.5 : (ratoSeta.containsMouse ? 0.85 : 1)
                activeFocusOnTab: true
                border.color: root.cTexto
                border.width: activeFocus ? 2 * root.u : 0
                Accessible.role: Accessible.Button
                Accessible.name: root.t.entrar
                Accessible.onPressAction: root.entrar()
                Keys.onReturnPressed: root.entrar()
                Keys.onEnterPressed: root.entrar()
                Keys.onSpacePressed: root.entrar()
                Canvas {
                    anchors.centerIn: parent
                    width: 20 * root.u
                    height: width
                    onPaint: {
                        var g = getContext("2d"), s = width / 20
                        g.reset(); g.scale(s, s)
                        g.strokeStyle = root.cSobreOuro; g.lineWidth = 2.4
                        g.lineCap = "round"; g.lineJoin = "round"
                        g.beginPath(); g.moveTo(3, 10); g.lineTo(17, 10)
                        g.moveTo(11, 4); g.lineTo(17, 10); g.lineTo(11, 16); g.stroke()
                    }
                }
                MouseArea {
                    id: ratoSeta
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.entrar()
                }
            }
            SequentialAnimation {
                id: abanar
                NumberAnimation { target: abano; property: "x"; to: 10 * root.u; duration: 50 }
                NumberAnimation { target: abano; property: "x"; to: -10 * root.u; duration: 90 }
                NumberAnimation { target: abano; property: "x"; to: 6 * root.u; duration: 80 }
                NumberAnimation { target: abano; property: "x"; to: 0; duration: 60 }
            }
        }
        Text {
            id: aviso
            anchors.top: caixaSenha.bottom
            anchors.topMargin: 12 * root.u
            width: parent.width
            wrapMode: Text.WordWrap
            color: root.cErro
            font.family: "Exo 2"
            font.pixelSize: 17 * root.u
        }
        Text {
            anchors.top: aviso.text !== "" ? aviso.bottom : caixaSenha.bottom
            anchors.topMargin: 12 * root.u
            visible: keyboard.capsLock
            text: root.t.caps
            color: root.cOuro
            font.family: "Exo 2"
            font.pixelSize: 17 * root.u
        }
        Lista {
            id: listaPessoas
            y: quem.y + quem.height + 8 * root.u
            width: parent.width
            modelo: userModel; papel: "realName"; papelAlt: "name"
            atual: root.utilizador
            u: root.u; fundo: root.cLista; cor: root.cTexto; destaque: root.cOuro; corDestaque: root.cSobreOuro
            onEscolhido: function(i) { root.utilizador = i; senha.text = ""; aviso.text = ""; senha.forceActiveFocus() }
        }
    }

    // barra de baixo
    Rectangle {
        id: rodape
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 76 * root.u
        color: root.escuro ? "#D90A0908" : "#E6FFFDF7"
        Rectangle { width: parent.width; height: 1; color: root.cOuro; opacity: 0.45 }
        Row {
            anchors.left: parent.left
            anchors.leftMargin: 108 * root.u
            anchors.verticalCenter: parent.verticalCenter
            spacing: 8 * root.u
            Botao {
                id: bSessao
                icone: "sessao"; u: root.u; cor: root.cTexto; destaque: root.cOuro
                texto: sessoes.count > root.sessao && sessoes.itemAt(root.sessao) ? sessoes.itemAt(root.sessao).nome : ""
                visible: sessoes.count > 0
                onClicado: listaSessoes.abrir()
            }
            Botao {
                id: bTeclado
                icone: "teclado"; u: root.u; cor: root.cTexto; destaque: root.cOuro
                texto: visible ? keyboard.layouts[keyboard.currentLayout].shortName.toUpperCase() : ""
                visible: keyboard.layouts !== undefined && keyboard.layouts.length > 1
                onClicado: keyboard.currentLayout = (keyboard.currentLayout + 1) % keyboard.layouts.length
            }
        }
        Row {
            anchors.right: parent.right
            anchors.rightMargin: 108 * root.u
            anchors.verticalCenter: parent.verticalCenter
            spacing: 8 * root.u
            Botao { icone: "suspender"; texto: root.t.susp; visible: sddm.canSuspend; u: root.u; cor: root.cTexto; destaque: root.cOuro; onClicado: sddm.suspend() }
            Botao { icone: "reiniciar"; texto: root.t.rein; visible: sddm.canReboot; u: root.u; cor: root.cTexto; destaque: root.cOuro; onClicado: sddm.reboot() }
            Botao { icone: "desligar"; texto: root.t.desl; visible: sddm.canPowerOff; u: root.u; cor: root.cTexto; destaque: root.cOuro; onClicado: sddm.powerOff() }
        }
    }
    Lista {
        id: listaSessoes
        x: 108 * root.u
        anchors.bottom: rodape.top
        anchors.bottomMargin: 8 * root.u
        modelo: sessionModel; papel: "name"
        atual: root.sessao
        u: root.u; fundo: root.cLista; cor: root.cTexto; destaque: root.cOuro; corDestaque: root.cSobreOuro
        onEscolhido: function(i) { root.sessao = i; senha.forceActiveFocus() }
    }

    // escurece ao entrar, para ligar com a animacao de entrada
    Rectangle {
        id: cortina
        anchors.fill: parent
        z: 100
        color: "#090807"
        opacity: 0
        Behavior on opacity { NumberAnimation { duration: 350 } }
    }

    Component.onCompleted: {
        if (escreverNome && campoNome.text === "") campoNome.forceActiveFocus()
        else senha.forceActiveFocus()
    }
}
