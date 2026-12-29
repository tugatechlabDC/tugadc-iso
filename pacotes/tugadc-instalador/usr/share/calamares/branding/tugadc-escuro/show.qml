/* Apresentação do instalador da TUGADC.
 * Os textos estão todos aqui: cada bloco da lista "paginas" é uma imagem.
 * As cores vêm de cores.js. */
import QtQuick
import "cores.js" as C

Item {
    id: root
    property bool activatedInCalamares: false
    property int atual: 0
    property int segundos: 14
    readonly property real u: Math.min(width / 880, height / 540)

    function onActivate() { activatedInCalamares = true }
    function onLeave() { activatedInCalamares = false }
    function ir(n) { atual = (n + paginas.length) % paginas.length; relogio.restart() }

    FontLoader { id: exo; source: "Exo2-Bold.ttf" }

    Timer { id: relogio; interval: root.segundos * 1000; repeat: true; running: root.activatedInCalamares; onTriggered: root.ir(root.atual + 1) }

    readonly property var paginas: [
        { tipo: "capa", fundo: "capa.jpg",
          titulo: qsTr("Bem-vindo à TUGADC"),
          texto: qsTr("A instalação já começou. Enquanto esperas, fica a conhecer o teu novo sistema.") },

        { tipo: "foto", fundo: "belem.jpg", icone: "layers",
          titulo: qsTr("Assente em Debian testing"),
          texto: qsTr("Uma das bases mais respeitadas do Linux, com programas recentes."),
          pontos: [["refresh-cw", qsTr("Atualizações contínuas, sem reinstalar")],
                   ["package", qsTr("Dezenas de milhares de programas")],
                   ["code-xml", qsTr("Gratuito e de código aberto")]] },

        { tipo: "ecra", fundo: "mapa.jpg", ecra: "ecra-menu.jpg", foco: "esquerda",
          titulo: qsTr("Ambiente KDE Plasma 6"),
          texto: qsTr("Moderno, rápido e fácil de usar desde o primeiro minuto."),
          pontos: [["panel-bottom", qsTr("Três painéis flutuantes")],
                   ["layout-grid", qsTr("Quatro ambientes de trabalho")],
                   ["search", qsTr("Procura tudo a partir do menu")]] },

        { tipo: "foto", fundo: "ponte25.jpg", icone: "feather",
          titulo: qsTr("Completo e leve"),
          texto: qsTr("Traz o que precisas e gasta pouca memória e pouco processador."),
          pontos: [["memory-stick", qsTr("Memória comprimida com ZRAM")],
                   ["gauge", qsTr("Sem indexação de ficheiros em segundo plano")],
                   ["power", qsTr("Serviços que só arrancam quando são precisos")]] },

        { tipo: "ecra", fundo: "mapa.jpg", ecra: "ecra-controlo.jpg", foco: "direita",
          titulo: qsTr("Tudo à mão"),
          texto: qsTr("O centro de controlo junta o essencial num só sítio."),
          pontos: [["wifi", qsTr("Wi-Fi, Bluetooth e VPN")],
                   ["volume-2", qsTr("Som, brilho e luz noturna")],
                   ["bot", qsTr("Assistentes de IA no painel")]] },

        { tipo: "duplo",
          titulo: qsTr("Claro ou escuro, tu escolhes"),
          texto: qsTr("Cores, ícones, cursores e wallpapers mudam em conjunto.") },

        { tipo: "gosto",
          titulo: qsTr("Personaliza ao teu gosto"),
          texto: qsTr("Pastas em 11 cores e 16 wallpapers desenhados para a TUGADC, com monumentos e estádios de Portugal.") },

        { tipo: "foto", fundo: "dluis.jpg", icone: "history",
          titulo: qsTr("Volta atrás quando precisares"),
          texto: qsTr("Com o sistema de ficheiros Btrfs, a TUGADC guarda pontos de restauro."),
          pontos: [["camera", qsTr("Um ponto novo antes de cada atualização")],
                   ["undo-2", qsTr("Escolhes o anterior no menu de arranque")],
                   ["shield-check", qsTr("Os teus documentos ficam como estão")]] },

        { tipo: "incluidas",
          titulo: qsTr("Pronto a usar"),
          texto: qsTr("As apps essenciais já vêm instaladas. No Discover encontras milhares de outras, também do Flathub."),
          apps: [["firefox", "Firefox"], ["discover", "Discover"], ["dolphin", "Dolphin"], ["vlc", "VLC"],
                 ["okular", "Okular"], ["gwenview", "Gwenview"], ["kate", "Kate"], ["spectacle", "Spectacle"]] },

        { tipo: "apps",
          titulo: qsTr("Criar, trabalhar e ouvir"),
          apps: [["clapperboard", qsTr("Gravador Studio"), qsTr("Grava e transmite com funções completas, ao nível do OBS Studio")],
                 ["file-text", qsTr("Suite Office"), qsTr("Textos, folhas de cálculo e apresentações, fácil de usar")],
                 ["headphones", qsTr("Leitor multimédia"), qsTr("Áudio, vídeo, rádio e podcasts")],
                 ["refresh-cw", qsTr("Conversor"), qsTr("Áudio, vídeo, documentos, imagens e ficheiros")]] },

        { tipo: "apps",
          titulo: qsTr("Os teus programas, venham de onde vierem"),
          apps: [["monitor", qsTr("Máquina Virtual"), qsTr("Windows, Linux e macOS, de forma leve")],
                 ["app-window", qsTr("Apps Windows"), qsTr("Instala programas EXE e MSI")],
                 ["smartphone", qsTr("Apps Android"), qsTr("Instala APK no computador")],
                 ["package", qsTr("Gestor de AppImage"), qsTr("Instala, atualiza e remove")],
                 ["globe", qsTr("Gestor de WebApps"), qsTr("Os teus sites como aplicações")],
                 ["cloud", qsTr("Google Drive"), qsTr("Todas as tuas contas num só sítio")]] },

        { tipo: "apps",
          titulo: qsTr("Cuidar do sistema sem complicações"),
          apps: [["circuit-board", qsTr("Drivers"), qsTr("Encontra e instala o que falta")],
                 ["list-start", qsTr("GRUB e Kernel"), qsTr("Gere o arranque e as versões do kernel")],
                 ["brush-cleaning", qsTr("Limpeza e otimização"), qsTr("Liberta espaço e acelera o sistema")],
                 ["memory-stick", qsTr("Libertar RAM"), qsTr("Com um widget próprio no painel")],
                 ["activity", qsTr("Gestor de tarefas"), qsTr("Vê e controla o que está a correr")],
                 ["square-terminal", qsTr("Terminal TUGADC"), qsTr("Com a cara do teu sistema")]] },

        { tipo: "apps",
          titulo: qsTr("Com a identidade da TUGADC"),
          apps: [["store", qsTr("Loja TUGADC"), qsTr("Descobre, instala e atualiza apps")],
                 ["palette", qsTr("Aparência"), qsTr("Muda o visual todo num só sítio")],
                 ["shapes", qsTr("Ícones exclusivos"), qsTr("Personalizáveis, na cor que quiseres")]] },

        { tipo: "foto", fundo: "descobrimentos.jpg", icone: "heart",
          titulo: qsTr("É teu, do princípio ao fim"),
          texto: qsTr("Um sistema português, feito para quem o usa."),
          pontos: [["eye-off", qsTr("Sem publicidade")],
                   ["user", qsTr("Sem conta online obrigatória")],
                   ["globe", qsTr("Em português e noutros idiomas")]] },

        { tipo: "capa", fundo: "capa.jpg",
          titulo: qsTr("Está quase"),
          texto: qsTr("Quando terminar, reinicia o computador e retira a pen. Novidades em github.com/tugatechlabDC") }
    ]

    Rectangle { anchors.fill: parent; color: C.base }

    Repeater {
        model: root.paginas
        delegate: Item {
            id: pag
            required property var modelData
            required property int index
            readonly property bool aqui: index === root.atual
            anchors.fill: parent
            opacity: aqui ? 1 : 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 700; easing.type: Easing.InOutQuad } }
            Loader {
                anchors.fill: parent
                // só carrega a página à vista e a seguinte
                active: pag.visible || pag.index === (root.atual + 1) % root.paginas.length
                property var d: pag.modelData
                property bool aqui: pag.aqui
                sourceComponent: ({ capa: capa, foto: foto, ecra: ecra, duplo: duplo, gosto: gosto, incluidas: incluidas, apps: apps })[pag.modelData.tipo]
            }
        }
    }

    component Titulo: Text {
        color: C.titulo; font.family: exo.name; font.bold: true; font.pixelSize: 31 * root.u
        wrapMode: Text.WordWrap; lineHeight: 1.02
    }
    component Corpo: Text {
        color: C.texto; font.pixelSize: 15.5 * root.u; wrapMode: Text.WordWrap; lineHeight: 1.2
    }
    component Icone: Image {
        property string nome
        source: nome ? "icones/" + nome + ".svg" : ""
        sourceSize: Qt.size(Math.round(width * 2), Math.round(height * 2)); smooth: true; mipmap: true
    }
    component Foto: Image { fillMode: Image.PreserveAspectCrop; smooth: true; mipmap: true; asynchronous: true }

    // coluna de texto usada em várias páginas
    component Lado: Rectangle {
        property var d
        width: root.width * 0.46; height: parent.height; color: C.base
        Column {
            anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; leftMargin: 40 * root.u; rightMargin: 30 * root.u }
            spacing: 14 * root.u
            Titulo { width: parent.width; text: d.titulo }
            Corpo { width: parent.width; text: d.texto }
            Item { width: 1; height: 4 * root.u }
            Repeater {
                model: d.pontos
                Row {
                    required property var modelData
                    width: parent.width; spacing: 13 * root.u
                    Icone { id: ic; nome: modelData[0]; width: 22 * root.u; height: width; anchors.verticalCenter: parent.verticalCenter }
                    Corpo { text: modelData[1]; width: parent.width - ic.width - parent.spacing; anchors.verticalCenter: parent.verticalCenter }
                }
            }
        }
        Rectangle { anchors.right: parent.right; width: Math.max(2, 2 * root.u); height: parent.height; color: C.ouro }
    }

    Component { id: capa
        Item {
            Foto { anchors.fill: parent; source: d.fundo }
            Rectangle {
                anchors.bottom: parent.bottom; width: parent.width; height: cc.height + 74 * root.u; color: C.faixa
                Rectangle { width: parent.width; height: Math.max(2, 2 * root.u); color: C.ouro }
                Column { id: cc
                    anchors { left: parent.left; leftMargin: 40 * root.u; right: parent.right; rightMargin: 40 * root.u; top: parent.top; topMargin: 22 * root.u }
                    spacing: 6 * root.u
                    Titulo { text: d.titulo; width: parent.width }
                    Corpo { text: d.texto; width: parent.width }
                }
            }
        }
    }
    Component { id: foto
        Item {
            Foto { x: root.width * 0.46; width: root.width * 0.54; height: parent.height; source: d.fundo }
            Lado { d: parent.parent.d }
        }
    }
    Component { id: ecra
        Item {
            clip: true
            Foto { x: root.width * 0.46; width: root.width * 0.54; height: parent.height; source: d.fundo }
            Rectangle {
                // moldura do ecrã, aproximada à zona que interessa
                x: root.width * 0.46 + 26 * root.u; anchors.verticalCenter: parent.verticalCenter
                width: root.width * 0.54 - 52 * root.u; height: width * 0.94; radius: 10 * root.u
                color: C.ouro
                Foto {
                    anchors { fill: parent; margins: Math.max(2, 2 * root.u) }
                    source: d.ecra
                    horizontalAlignment: d.foco === "direita" ? Image.AlignRight : Image.AlignLeft
                    verticalAlignment: Image.AlignBottom
                }
            }
            Lado { d: parent.parent.d }
        }
    }
    Component { id: duplo
        Item {
            Column {
                anchors { top: parent.top; topMargin: 34 * root.u; left: parent.left; right: parent.right; leftMargin: 40 * root.u; rightMargin: 40 * root.u }
                spacing: 6 * root.u
                Titulo { text: d.titulo; width: parent.width }
                Corpo { text: d.texto; width: parent.width }
            }
            Rectangle {
                anchors { bottom: parent.bottom; bottomMargin: 46 * root.u; horizontalCenter: parent.horizontalCenter }
                height: root.height - 184 * root.u; width: Math.min(height * 16 / 9, root.width - 80 * root.u); radius: 8 * root.u; color: C.ouro
                Foto { anchors { fill: parent; margins: Math.max(2, 2 * root.u) } source: "duplo.jpg" }
            }
        }
    }
    Component { id: gosto
        Item {
            Column {
                anchors { top: parent.top; topMargin: 34 * root.u; left: parent.left; right: parent.right; leftMargin: 40 * root.u; rightMargin: 40 * root.u }
                spacing: 6 * root.u
                Titulo { text: d.titulo; width: parent.width }
                Corpo { text: d.texto; width: parent.width }
                Item { width: 1; height: 8 * root.u }
                Row {
                    id: pastas; width: parent.width; spacing: (width - 11 * 56 * root.u) / 10
                    Repeater { model: ["dourado", "laranja", "vermelho", "rosa", "roxo", "azul", "ciano", "verde", "castanho", "cinzento", "preto"]
                        Icone { required property string modelData; nome: "pasta-" + modelData; width: 56 * root.u; height: width } }
                }
                Item { width: 1; height: 6 * root.u }
                Grid {
                    columns: 4; spacing: 12 * root.u; width: parent.width
                    Repeater { model: 8
                        Foto { required property int index; source: "w" + (index + 1) + ".jpg"; width: (parent.width - 36 * root.u) / 4
                               height: Math.min(width * 9 / 16, (root.height - 330 * root.u) / 2) } }
                }
            }
        }
    }
    Component { id: incluidas
        Item {
            Column {
                anchors { top: parent.top; topMargin: 44 * root.u; left: parent.left; right: parent.right; leftMargin: 40 * root.u; rightMargin: 40 * root.u }
                spacing: 6 * root.u
                Titulo { text: d.titulo; width: parent.width }
                Corpo { text: d.texto; width: Math.min(parent.width, 620 * root.u) }
                Item { width: 1; height: 26 * root.u }
                Grid {
                    columns: 4; width: parent.width; rowSpacing: 28 * root.u
                    Repeater { model: d.apps
                        Column { required property var modelData; width: parent.width / 4; spacing: 10 * root.u
                            Icone { nome: "app-" + modelData[0]; width: 82 * root.u; height: width; anchors.horizontalCenter: parent.horizontalCenter }
                            Corpo { text: modelData[1]; anchors.horizontalCenter: parent.horizontalCenter } } }
                }
            }
        }
    }
    Component { id: apps
        Item {
            readonly property int linhas: Math.ceil(d.apps.length / g.columns)
            Column {
                anchors { top: parent.top; topMargin: 36 * root.u; left: parent.left; right: parent.right; leftMargin: 40 * root.u; rightMargin: 40 * root.u }
                spacing: 6 * root.u
                Titulo { text: d.titulo; width: parent.width }
                Corpo { text: qsTr("Apps exclusivas da TUGADC, a caminho nas próximas versões."); width: parent.width; color: C.destaque }
            }
            Grid {
                id: g
                columns: d.apps.length === 3 ? 1 : 2; spacing: 14 * root.u
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 40 * root.u; rightMargin: 40 * root.u; bottomMargin: 46 * root.u }
                height: root.height - 172 * root.u
                Repeater { model: d.apps
                    Rectangle {
                        id: cartao
                        required property var modelData
                        required property int index
                        width: (g.width - (g.columns - 1) * g.spacing) / g.columns
                        height: Math.min(168 * root.u, (g.height - (linhas - 1) * g.spacing) / linhas)
                        radius: 10 * root.u; color: C.cartao; border.color: C.linha; border.width: 1
                        Row {
                            anchors { fill: parent; margins: 16 * root.u }
                            spacing: 16 * root.u
                            Icone { id: ci; nome: modelData[0]; width: 40 * root.u; height: width; anchors.verticalCenter: parent.verticalCenter }
                            Column {
                                width: parent.width - ci.width - parent.spacing; anchors.verticalCenter: parent.verticalCenter; spacing: 3 * root.u
                                Text { text: modelData[1]; color: C.titulo; font.family: exo.name; font.bold: true; font.pixelSize: 18 * root.u; width: parent.width; wrapMode: Text.WordWrap }
                                Corpo { text: modelData[2]; font.pixelSize: 13.5 * root.u; lineHeight: 1.12; width: parent.width }
                            }
                        }
                    }
                }
            }
        }
    }

    // indicador das páginas: também serve para saltar
    Row {
        anchors { bottom: parent.bottom; bottomMargin: 16 * root.u; left: parent.left; leftMargin: 40 * root.u }
        spacing: 7 * root.u
        Repeater {
            model: root.paginas.length
            Rectangle {
                required property int index
                width: (index === root.atual ? 24 : 8) * root.u; height: 8 * root.u; radius: height / 2
                color: index === root.atual ? C.ouro : C.ponto; border.color: C.pontoLinha; border.width: 1
                Behavior on width { NumberAnimation { duration: 250 } }
                MouseArea { anchors { fill: parent; margins: -5 * root.u } onClicked: root.ir(index); cursorShape: Qt.PointingHandCursor }
            }
        }
    }
    focus: true
    Keys.onRightPressed: ir(atual + 1)
    Keys.onLeftPressed: ir(atual - 1)
}
