#!/bin/bash
# DG Nexus - instalador
# Instala o Nexus só para o SEU usuário. Não usa sudo e não mexe em arquivos do sistema.

ORIGEM="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DESTINO="$HOME/.local/share/dg-nexus"
BIN="$HOME/.local/bin"
BASHRC="$HOME/.bashrc"
MARCA_INI="# >>> DG Nexus >>>"
MARCA_FIM="# <<< DG Nexus <<<"

instalar() {
    if [ -z "$HOME" ] || [ ! -d "$HOME" ]; then
        echo "❌ Não consegui achar a sua pasta pessoal (HOME)."
        return 1
    fi

    if ! command -v python3 >/dev/null 2>&1; then
        echo "❌ O Nexus precisa do Python 3, e ele não foi encontrado."
        return 1
    fi

    for f in bin/nexus bin/nx core/buscar.py shell/nexus.bash uninstall.sh; do
        if [ ! -f "$ORIGEM/$f" ]; then
            echo "❌ Arquivo faltando no projeto: $f"
            return 1
        fi
    done

    # não sobrescreve nada que não seja do Nexus
    for n in nexus nx; do
        if [ -e "$BIN/$n" ] || [ -L "$BIN/$n" ]; then
            if [ "$(readlink "$BIN/$n")" != "$DESTINO/bin/$n" ]; then
                echo "❌ Já existe algo seu em $BIN/$n que não é do Nexus."
                echo "   Por segurança, não vou sobrescrever. Mude o nome dele e rode de novo."
                return 1
            fi
        fi
    done

    echo ""
    echo "=========================================="
    echo "  DG Nexus - instalação"
    echo "=========================================="
    echo ""
    echo "  O instalador vai:"
    echo "   1. Copiar o Nexus para:  $DESTINO"
    echo "   2. Criar os comandos 'nexus' e 'nx' em:  $BIN"
    echo "   3. Adicionar um bloco no seu $BASHRC"
    echo "      (com cópia de segurança antes), que ativa:"
    echo "      - aviso discreto quando um comando dá erro"
    echo "      - sugestão quando você erra o nome de um comando"
    echo ""
    echo "  Não usa sudo, não mexe em arquivos do sistema e não usa internet."
    echo "  Para remover tudo depois:  nexus desinstalar"
    echo ""
    read -r -p "  Continuar com a instalação? [s/N]: " resposta
    case "$resposta" in
        s|S|sim|SIM) ;;
        *) echo "  Cancelado. Nada foi alterado."; return 0 ;;
    esac

    # 1) cópia de segurança do .bashrc (antes de qualquer mudança)
    [ -f "$BASHRC" ] || touch "$BASHRC"
    COPIA="$BASHRC.dgnexus-backup-$(date +%Y%m%d-%H%M%S)"
    if ! cp "$BASHRC" "$COPIA"; then
        echo "❌ Não consegui fazer a cópia de segurança. Parei sem alterar nada."
        return 1
    fi

    # 2) copia o Nexus
    mkdir -p "$DESTINO" "$BIN" || return 1
    if [ "$ORIGEM" != "$DESTINO" ]; then
        rm -rf "$DESTINO/bin" "$DESTINO/core" "$DESTINO/base" "$DESTINO/shell"
        cp -r "$ORIGEM/bin" "$ORIGEM/core" "$ORIGEM/base" "$ORIGEM/shell" "$DESTINO/" || return 1
        cp "$ORIGEM/install.sh" "$ORIGEM/uninstall.sh" "$DESTINO/" || return 1
    fi
    chmod +x "$DESTINO/bin/nexus" "$DESTINO/bin/nx" "$DESTINO/install.sh" "$DESTINO/uninstall.sh"

    # 3) cria os comandos
    ln -sf "$DESTINO/bin/nexus" "$BIN/nexus"
    ln -sf "$DESTINO/bin/nx" "$BIN/nx"

    # 4) bloco no .bashrc (remove o antigo, se existir, e coloca o novo)
    sed -i "/$MARCA_INI/,/$MARCA_FIM/d" "$BASHRC"
    cat >> "$BASHRC" <<EOF

$MARCA_INI
# Adicionado pelo instalador do DG Nexus. Para remover: nexus desinstalar
case ":\$PATH:" in
    *":\$HOME/.local/bin:"*) ;;
    *) export PATH="\$HOME/.local/bin:\$PATH" ;;
esac
[ -f "\$HOME/.local/share/dg-nexus/shell/nexus.bash" ] && . "\$HOME/.local/share/dg-nexus/shell/nexus.bash"
$MARCA_FIM
EOF

    echo ""
    echo "  ✅ DG Nexus instalado!"
    echo "  📄 Cópia de segurança do .bashrc: $COPIA"
    echo ""
    echo "  Agora ABRA UM NOVO TERMINAL e teste:"
    echo "     nexus"
    echo "     nexus como ver espaço em disco"
    echo ""
    return 0
}

instalar
exit $?