#!/bin/bash
# Publica a ISO de uma pasta em GitHub Releases. Uso: scripts/publicar.sh PASTA
set -euo pipefail
cd "$1"
iso=$(basename "$(ls ./*.iso)")
v=${iso#tugadc-}; v=${v%-amd64.iso}
sha256sum -c "$iso.sha256"
{
    echo "Versão de teste da TUGADC Linux. Não a uses em computadores com dados importantes."
    echo
    # o GitHub só aceita ficheiros até 2 GB
    if [ "$(stat -c %s "$iso")" -ge 2147483648 ]; then
        split -b 1900M -d "$iso" "$iso.parte"
        rm "$iso"
        echo "A ISO vai em partes, porque o GitHub só aceita ficheiros até 2 GB. Descarrega todas para a mesma pasta e junta-as:"
        echo
        echo "**Linux:** \`cat $iso.parte* > $iso\`"
        echo
        echo "**Windows** (linha de comandos): \`copy /b $(ls "$iso".parte* | paste -sd+ | sed 's/+/ + /g') $iso\`"
        echo
        echo "Para confirmar que ficou bem, no Linux: \`sha256sum -c $iso.sha256\`"
    fi
} > /tmp/nota.md
cat /tmp/nota.md
gh release create "v$v-${GITHUB_RUN_NUMBER:-1}" ./* -R "$GITHUB_REPOSITORY" --target "$GITHUB_SHA" --prerelease --title "TUGADC $v" --notes-file /tmp/nota.md
