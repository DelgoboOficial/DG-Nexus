#!/bin/bash
# DG Nexus - desinstalador
# Remove só o que o instalador criou.

DESTINO="$HOME/.local/share/dg-nexus"
BIN="$HOME/.local/bin"
BASHRC="$HOME/.bashrc"
MARCA_INI="# >>> DG Nexus >>>"
MARCA_FIM="# <<< DG Nexus <<<"

desinstalar() {
    if [ -z "$HOME" ] || [ ! -d "$HOME" ]; then
        echo "❌ Não consegui achar a sua pasta pessoal (HOME)."
        return 1
    fi

    echo ""
    echo "=========================================="
    echo "  DG Nexus - desinstalação"
    echo "=========================================="
    echo ""
    echo "  Vai ser removido:"
    echo "   - o bloco do DG Nexus no seu $BASHRC (com cópia de segurança)"
    echo "   - os comandos 'nexus' e 'nx' em $BIN"
    echo "   - a pasta $DESTINO"
    echo ""
    echo "  A pasta do projeto que você baixou/criou NÃO é apagada."
    echo ""
    read -r -p "  Remover o DG Nexus? [s/N]: " resposta
    case "$resposta" in
        s|S|sim|SIM) ;;
        *) echo "  Cancelado. Nada foi alterado."; return 0 ;;
    esac

    if [ -f "$BASHRC" ] && grep -qF "$MARCA_INI" "$BASHRC"; then
        COPIA="$BASHRC.dgnexus-backup-$(date +%Y%m%d-%H%M%S)"
        if ! cp "$BASHRC" "$COPIA"; then
            echo "❌ Não consegui fazer a cópia de segurança. Parei sem alterar nada."
            return 1
        fi
        sed -i "/$MARCA_INI/,/$MARCA_FIM/d" "$BASHRC"
        echo "  ✅ Bloco removido do .bashrc (cópia: $COPIA)"
    fi

    for n in nexus nx; do
        if [ -L "$BIN/$n" ] && [ "$(readlink "$BIN/$n")" = "$DESTINO/bin/$n" ]; then
            rm -f "$BIN/$n"
            echo "  ✅ Comando '$n' removido"
        fi
    done

    if [ -d "$DESTINO" ]; then
        rm -rf "$DESTINO"
        echo "  ✅ Pasta $DESTINO removida"
    fi

    echo ""
    echo "  Pronto! Feche e abra o terminal para o Nexus sumir por completo."
    echo ""
    return 0
}

desinstalar
exit $?