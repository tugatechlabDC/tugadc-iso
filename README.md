# TUGADC

Distribuição Linux portuguesa, baseada em Debian testing com KDE Plasma.
Criada por David Caixinha. Este repositório constrói a ISO.

**Estado: 0.5, em teste.** Arranca a partir de uma pen para experimentar e já se instala no disco.

## Construir a ISO no GitHub

1. Abre o separador **Actions** e escolhe **Construir ISO**.
2. Carrega em **Run workflow**.
3. No fim, abre a execução e descarrega, em **Artifacts**:
   - `tugadc-iso`: a ISO, a soma SHA-256 e a lista de pacotes
   - `fotografias-do-teste`: imagens da ISO a arrancar em BIOS e em UEFI

Para a disponibilizar a toda a gente:

1. Corre **Testar instalação**, que a instala em três máquinas virtuais.
2. Corre **Publicar ISO**. Fica em Releases; se passar de 2 GB, vai dividida em partes.

## Construir no teu PC

Precisa do Docker e de cerca de 30 GB livres:

```
sudo docker run --rm --privileged -v "$PWD":/obra -w /obra debian:testing bash scripts/construir.sh
```

A ISO fica na pasta `saida/`.

## Experimentar

- Grava a ISO numa pen ou abre-a numa máquina virtual com pelo menos 4 GB de RAM.
- A sessão entra sozinha. Utilizador: `tugadc`. Palavra-passe: `live`.
- Para ver o ecrã de início de sessão, termina a sessão.

## O que está em cada pasta

| Pasta | Conteúdo |
|---|---|
| `config/package-lists/` | Pacotes da ISO. Um `?` marca os opcionais |
| `config/hooks/normal/` | Definições aplicadas ao sistema e menu de arranque |
| `config/includes.chroot/etc/` | Desempenho: `zramswap`, `sysctl`, discos e módulos do kernel |
| `repositorio/` | Ligação ao repositório APT da app de kernels |
| `pacotes/tugadc-visual/` | GRUB, Plymouth, SDDM, animação de entrada, temas, painéis e wallpapers |
| `pacotes/tugadc-icones/` | Ícones Kora e cursores Future |
| `pacotes/tugadc-widgets/` | Laetum Control Center, Mike Desktop e ChatAI |
| `pacotes/tugadc-instalador/` | Instalador Calamares: visual, banners, traduções e opções de disco. Vê `usr/share/doc/tugadc-instalador/LEIA-ME` |
| `pacotes/tugadc-pontos/` | Pontos de restauro com Btrfs, também no menu de arranque |
| `pacotes/tugadc-definicoes/` | Nome do sistema, definições do Plasma e do Firefox, NumLock e Fastfetch |
| `scripts/` | Construção, verificação dos pacotes e teste de arranque |
| `VERSAO` | Número da versão (mudar também em `tugadc-definicoes/usr/lib/os-release`) |

## Licença

GPL-3.0 ou posterior. O tipo de letra Exo 2 usa a licença OFL 1.1.

A TUGADC inclui trabalho de outros autores, com pequenas adaptações:

- Ícones [Kora](https://github.com/bikass/kora), de bikass (GPL-3)
- Cursores Future, de [yeyushengfan258](https://github.com/yeyushengfan258/Future-cursors) e [CTravkin](https://github.com/CTravkin/Future_Cursors) (GPL-3)
- Estilo [Dream Color Plasma](https://github.com/L4ki/Dream-Plasma-Themes), de L4ki (GPL-3)
- [Laetum Control Center](https://github.com/PcmciaKai/Laetum-Control-Center), de PcmciaKai (GPL-3)
- [Mike Desktop](https://github.com/MikeDevQH/plasma6-widget-desktop), de MikeDevQH (GPL-3)
- [ChatAI](https://github.com/DenysMb/ChatAI-Plasmoid), de Denys Madureira e Bruno Gonçalves (GPL-2 ou posterior)

A ISO inclui também a extensão [uBlock Origin](https://github.com/gorhill/uBlock), de Raymond Hill (GPL-3), e a [Auto Tab Discard](https://github.com/rNeomy/auto-tab-discard), de tlintspr (MPL-2.0), ambas sem alterações.

As alterações estão indicadas em `pacotes/*/usr/share/doc/*/copyright`.

A TUGADC é baseada em Debian, mas não é um projeto oficial do Debian.
