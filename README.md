# TUGADC

Distribuição Linux portuguesa, baseada em Debian testing com KDE Plasma.
Criada por David Caixinha. Este repositório constrói a ISO.

**Estado: 0.1, em teste.** Esta versão só arranca em modo live (experimentar sem instalar). O instalador chega na 0.2.

## Construir a ISO no GitHub

1. Abre o separador **Actions** e escolhe **Construir ISO**.
2. Carrega em **Run workflow**.
3. No fim, abre a execução e descarrega, em **Artifacts**:
   - `tugadc-iso`: a ISO, a soma SHA-256 e a lista de pacotes
   - `fotografias-do-teste`: imagens da ISO a arrancar em BIOS e em UEFI

Se ligares a opção **Publicar também em Releases**, a ISO fica disponível para toda a gente. Se passar de 2 GB, vai dividida em partes.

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
| `pacotes/tugadc-visual/` | GRUB, Plymouth, SDDM, animação de entrada, temas e wallpapers |
| `pacotes/tugadc-definicoes/` | Nome do sistema, tema escuro e apps por defeito |
| `scripts/` | Construção, verificação dos pacotes e teste de arranque |
| `VERSAO` | Número da versão (mudar também em `tugadc-definicoes/usr/lib/os-release`) |

## Licença

GPL-3.0 ou posterior. O tipo de letra Exo 2 usa a licença OFL 1.1.

A TUGADC é baseada em Debian, mas não é um projeto oficial do Debian.
