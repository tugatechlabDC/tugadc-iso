// TUGADC: tres paineis redondos em baixo
var ecras = desktopsForActivity(currentActivity());
for (var i = 0; i < ecras.length; i++) {
    ecras[i].wallpaperPlugin = "org.kde.image";
}

function painel(lado) {
    var p = new Panel;
    p.location = "bottom";
    p.alignment = lado;
    p.lengthMode = "fit";
    p.height = 44;
    p.floating = true;
    p.floatingApplets = true;
    p.opacity = "adaptive";
    p.hiding = "none";
    return p;
}
function por(p, tipo, grupo, valores) {
    var w = p.addWidget(tipo);
    if (w && grupo) {
        w.currentConfigGroup = [grupo];
        for (var k in valores) w.writeConfig(k, valores[k]);
        w.reloadConfig();
    }
    return w;
}

// esquerda: menu e areas de trabalho
var e = painel("left");
por(e, "org.kde.plasma.kickoff", "General", {icon: "tugadc", favorites: [
    "preferred://browser", "org.kde.discover.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop",
    "org.kde.kate.desktop", "vlc.desktop", "org.kde.plasma-systemmonitor.desktop", "systemsettings.desktop"
]});
por(e, "com.mike.desktop", "Pills", {pillsDotSize: 4, pillsLineLength: 8, pillsGap: 3, pillsMargin: 3});

// centro: aplicacoes
var c = painel("center");
por(c, "org.kde.plasma.icontasks", "General", {launchers: [
    "applications:firefox-esr.desktop",
    "applications:org.kde.discover.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:org.kde.kate.desktop",
    "applications:systemsettings.desktop"
], iconSpacing: 1});

// direita: ChatAI, bandeja, centro de controlo e relogio
var d = painel("right");
por(d, "ChatAI-Plasmoid", "General", {loadOnStartup: false});
// o widget de impressao mantinha o servico de impressao sempre ligado; continua disponivel nas definicoes da bandeja
var b = por(d, "org.kde.plasma.systemtray");
b.currentConfigGroup = ["General"];
var semImpressao = function (x) { return x && x !== "org.kde.plasma.printmanager"; };
var itens = String(b.readConfig("extraItems")).split(",").filter(semImpressao);
if (itens.length) b.writeConfig("extraItems", itens);
b.writeConfig("knownItems", itens.concat(["org.kde.plasma.printmanager"]));
b.reloadConfig();
por(d, "local.laetum.controlcenter", "General", {
    showNetworkIndicator: false, showVolumeIndicator: false,
    headerBadge: 3, showPrintQueue: false, showBatteryIndicator: false, showNotificationIndicator: false,
    tiles: ["wifi", "bluetooth", "nightlight", "dnd", "airplane", "powerprofile", "microphone",
            "keepawake", "darkmode", "clipboard", "colorpicker", "screenshot", "hotspot", "vpn"]
});
por(d, "org.kde.plasma.digitalclock", "Appearance", {showDate: true, dateFormat: "custom", customDateFormat: "dd/MM/yy"});
