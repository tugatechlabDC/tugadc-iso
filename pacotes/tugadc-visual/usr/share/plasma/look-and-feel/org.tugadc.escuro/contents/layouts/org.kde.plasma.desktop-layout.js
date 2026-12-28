// Painel e desktop por defeito da TUGADC
loadTemplate("org.kde.plasma.desktop.defaultPanel");

var ecras = desktopsForActivity(currentActivity());
for (var i = 0; i < ecras.length; i++) {
    ecras[i].wallpaperPlugin = "org.kde.image";
}

var paineis = panels();
for (var p = 0; p < paineis.length; p++) {
    var pecas = paineis[p].widgets();
    for (var w = 0; w < pecas.length; w++) {
        var tipo = pecas[w].type;
        if (tipo === "org.kde.plasma.kickoff") {
            pecas[w].currentConfigGroup = ["General"];
            pecas[w].writeConfig("icon", "tugadc");
        } else if (tipo === "org.kde.plasma.icontasks") {
            pecas[w].currentConfigGroup = ["General"];
            pecas[w].writeConfig("launchers", [
                "applications:org.kde.dolphin.desktop",
                "applications:firefox-esr.desktop",
                "applications:org.kde.discover.desktop",
                "applications:systemsettings.desktop"
            ]);
        }
    }
}
