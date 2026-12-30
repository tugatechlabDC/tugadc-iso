# Ligação ao repositório APT da app de kernels

| Ficheiro | Para que serve |
|---|---|
| `tugadc-kernel-installer.sources` | Endereço do repositório (GitHub Pages) |
| `tugadc.gpg` | Chave pública com que o repositório é assinado |

`scripts/construir.sh` usa estes ficheiros para descarregar a app e confirmar a assinatura.
No sistema instalado, a ligação e a chave vêm dentro do próprio `.deb` da app; é por aí que o
Discover e o `apt` recebem as versões novas.

Se mudares a chave ou o endereço no repositório da app, copia para aqui os ficheiros novos
(`tugadc.gpg` e `tugadc-kernel-installer.sources`, no ramo `gh-pages`).

**A pasta `config/archives/` fica vazia de propósito.** A mesma ligação em dois ficheiros, com e
sem `Signed-By`, faz o `apt` parar com erro em todo o sistema.
