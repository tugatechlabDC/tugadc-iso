#!/bin/bash
# Confirma que todos os pacotes das listas existem no Debian, antes de gastar tempo a construir.
# Os opcionais ("?") que existirem passam para uma lista gerada.
set -euo pipefail
cd "$(dirname "$0")/.."

existe() {
    local info
    info=$(apt-cache policy "$1")
    [[ $info =~ Candidate:\ [^\(] ]]
}

saida=construcao/config/package-lists
faltam=()
for lista in config/package-lists/*.list.chroot; do
    destino="$saida/$(basename "$lista")"
    : > "$destino"
    while read -r p; do
        p=${p%%#*}
        p=$(tr -d '[:space:]' <<<"$p")
        [ -n "$p" ] || continue
        nome=${p#\?}
        if [[ $nome == tugadc-* ]] || existe "$nome"; then
            echo "$nome" >> "$destino"
        elif [[ $p == \?* ]]; then
            echo "opcional ignorado: $nome"
        else
            faltam+=("$nome")
        fi
    done < "$lista"
done

if [ ${#faltam[@]} -gt 0 ]; then
    echo "::error::Pacotes que não existem no Debian testing neste momento: ${faltam[*]}"
    exit 1
fi
echo "Todos os pacotes obrigatórios existem."
