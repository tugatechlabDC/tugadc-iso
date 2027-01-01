// TUGADC: o Firefox usa o idioma do sistema
pref("intl.locale.requested", "");
// "Usar as definições de desempenho recomendadas" vem desligado
pref("browser.preferences.defaultPerformanceSettings.enabled", false);
// menos processos e menos memoria: 2 processos para as paginas (o normal e 8)
pref("dom.ipc.processCount", 2);
// quando a memoria escasseia, larga os separadores parados
pref("browser.tabs.unloadOnLowMemory", true);
