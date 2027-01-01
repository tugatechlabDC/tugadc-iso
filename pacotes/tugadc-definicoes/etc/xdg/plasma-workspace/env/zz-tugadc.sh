# TUGADC: definicoes por defeito do Plasma (lido no inicio da sessao)
XDG_CONFIG_DIRS="/usr/share/tugadc/xdg:${XDG_CONFIG_DIRS:-/etc/xdg}"

# maquina virtual sem aceleracao 3D: o painel (e so ele) e desenhado pelo processador
if [ -n "${XDG_RUNTIME_DIR:-}" ] && /usr/lib/tugadc/modo-leve 2>/dev/null; then
    mkdir -p "$XDG_RUNTIME_DIR/tugadc-leve" &&
        printf '[QtQuickRendererSettings]\nSceneGraphBackend=software\n' > "$XDG_RUNTIME_DIR/tugadc-leve/plasmashellrc" &&
        XDG_CONFIG_DIRS="$XDG_RUNTIME_DIR/tugadc-leve:$XDG_CONFIG_DIRS"
fi
export XDG_CONFIG_DIRS

# os menus dos paineis so sao preparados quando se abrem: poupa memoria
export PLASMA_PRELOAD_POLICY=none

# o Plasma em Wayland tem a sua propria configuracao de teclado: na primeira
# sessao copia-se a do sistema
if [ ! -e "${XDG_CONFIG_HOME:-$HOME/.config}/kxkbrc" ] && [ -r /etc/default/keyboard ]; then
    (
        . /etc/default/keyboard
        if [ -n "${XKBLAYOUT:-}" ]; then
            mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}"
            printf '[Layout]\nLayoutList=%s\nVariantList=%s\nUse=true\n' \
                "$XKBLAYOUT" "${XKBVARIANT:-}" > "${XDG_CONFIG_HOME:-$HOME/.config}/kxkbrc"
        fi
    ) || true
fi
