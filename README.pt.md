# LinMemoryCleaner

🌐 **Language / Dil / Langue / Idioma / Sprache / 语言 / 言語 / भाषा**: [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Español](README.es.md) | [Português](README.pt.md) | [Deutsch](README.de.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [हिन्दी](README.hi.md)

Libere RAM no Linux sem fechar nenhum aplicativo. **LinMemoryCleaner** é um limpador de memória nativo em Python/GTK4 inspirado no Windows Memory Cleaner. Ele nunca encerra aplicativos nem lhes envia sinais, e nunca deixa o swap desativado.

> Projeto não oficial, sem ligação com o Windows Memory Cleaner. Não contém nenhum código dele.

<p align="center">
  <img src="docs/screenshot-main.png" width="420" alt="Janela principal do LinMemoryCleaner">
  <img src="docs/screenshot-about.png" width="420" alt="Janela Sobre do LinMemoryCleaner">
</p>

## Recursos

- **Áreas de memória**, cada uma pode ser ativada ou desativada:
  - **Compactação de memória:** desfragmenta a memória livre (`vm/compact_memory`)
  - **Páginas modificadas:** grava as páginas modificadas no disco (`sync`)
  - **Dentries e inodes:** libera o cache dentry/inode recuperável (`drop_caches=2`)
  - **Cache de páginas:** libera o cache de arquivos limpo (`drop_caches=1`)
  - **Conjunto de trabalho:** o kernel move a memória ociosa dos aplicativos para o swap (zram ou disco) via `memory.reclaim` do cgroup v2; os aplicativos continuam rodando
  - **Swap:** traz o swap de volta para a RAM, só quando cabe com uma margem de segurança
- Processos podem ser excluídos da etapa de conjunto de trabalho (`gnome-shell` por padrão)
- Otimização automática a cada N horas ou quando a memória livre fica abaixo de uma porcentagem
- Medidores ao vivo de memória física e virtual (swap)
- Iniciar com o sistema, iniciar minimizado, prioridade baixa, notificações, atalho no menu de aplicativos
- 9 idiomas de interface (segue o idioma do sistema, selecionável no aplicativo)

## Instalação

Baixe os pacotes na página [Releases](https://github.com/oguzhan-ozi/LinMemoryCleaner/releases/latest).

**Debian / Ubuntu / Mint**

```bash
sudo apt install ./linmemorycleaner_1.0.0_all.deb
```

**Fedora / openSUSE / RHEL**

```bash
sudo dnf install ./linmemorycleaner-1.0.0-1.noarch.rpm
```

**AppImage**

```bash
chmod +x LinMemoryCleaner-x86_64.AppImage
./LinMemoryCleaner-x86_64.AppImage   # precisa de python3, PyGObject, GTK 4 e libadwaita no sistema
```

**Executar a partir do código-fonte**

```bash
git clone https://github.com/oguzhan-ozi/LinMemoryCleaner && cd LinMemoryCleaner
python3 bin/linmemorycleaner
```

Dependências: Python 3, PyGObject + GTK 4 + libadwaita, `pkexec` (polkit). A etapa de conjunto de trabalho precisa do Linux 5.19 ou mais recente com cgroup v2.

## Uso

Escolha as áreas de memória e clique em **Otimizar**. A primeira otimização pede sua senha uma vez (pkexec), porque limpar os caches exige root. O resultado mostra o uso de RAM e swap antes e depois.

## Como funciona

A janela roda com o seu usuário. O trabalho de root é feito por um pequeno auxiliar (o mesmo arquivo iniciado com `--helper`) que o pkexec inicia uma vez e que fica ativo até a janela fechar. A ordem é: swap para a RAM, `sync`, `drop_caches`, conjunto de trabalho, compactação. Se uma etapa falhar, as outras ainda são executadas.

## Desenvolvedor

**Oğuzhan Arslan** · [github.com/oguzhan-ozi](https://github.com/oguzhan-ozi)

## Licença

MIT, veja o arquivo [`LICENSE`](LICENSE).
