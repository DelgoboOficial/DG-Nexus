# DG Nexus - integração com o terminal (Bash)
# Carregado pelo ~/.bashrc. Só atua em terminais interativos.

[[ $- == *i* ]] || return 0
command -v nexus >/dev/null 2>&1 || return 0

# ---------- nexus erro: explica o último comando ----------
nexus() {
    if [ "${1:-}" = "erro" ] && [ $# -eq 1 ] && [ -n "${_NEXUS_CMD:-}" ]; then
        NEXUS_ULTIMO_CMD="$_NEXUS_CMD" NEXUS_ULTIMO_COD="$_NEXUS_COD" command nexus --ultimo
    else
        command nexus "$@"
    fi
}

# ---------- aviso discreto quando um comando dá erro ----------
_nexus_prompt() {
    local codigo=$?
    local num cmd primeira resto

    read -r num cmd <<< "$(HISTTIMEFORMAT= history 1)"
    [ -z "$num" ] && return $codigo
    # mesma linha de antes (Enter vazio): não repete o aviso
    [ "$num" = "${_NEXUS_NUM:-}" ] && return $codigo
    _NEXUS_NUM="$num"

    primeira="${cmd%% *}"
    case "$primeira" in
        nexus|nx|"") return $codigo ;;
    esac

    _NEXUS_CMD="$cmd"
    _NEXUS_COD="$codigo"

    if [ "$primeira" = "sudo" ]; then
        resto="${cmd#sudo }"
        primeira="${resto%% *}"
    fi

    if [ "$codigo" -ne 0 ] && [ "${NEXUS_AVISOS:-1}" != "0" ]; then
        case "$codigo" in
            127|130|141|143) ;;   # comando inexistente, Ctrl+C, etc.
            *)
                case "$primeira" in
                    grep|egrep|fgrep|diff|cmp|test|"["|pgrep|which|type|command|true|false) ;;
                    *)
                        printf '\033[2m💡 Nexus: deu erro (código %s). Digite "nexus erro" pra entender.\033[0m\n' "$codigo" >&2
                        ;;
                esac
                ;;
        esac
    fi

    return $codigo
}

if [[ "${PROMPT_COMMAND:-}" != *_nexus_prompt* ]]; then
    PROMPT_COMMAND="_nexus_prompt${PROMPT_COMMAND:+;$PROMPT_COMMAND}"
fi

# ---------- "você quis dizer...?" quando o nome do comando está errado ----------
if [ -z "${_NEXUS_CNF_OK:-}" ]; then
    # guarda o aviso original do sistema (se existir) para continuar funcionando
    if declare -F command_not_found_handle >/dev/null 2>&1; then
        eval "_nexus_cnf_original() $(declare -f command_not_found_handle | tail -n +2)"
    fi

    command_not_found_handle() {
        local codigo=127
        if declare -F _nexus_cnf_original >/dev/null 2>&1; then
            _nexus_cnf_original "$@"
            codigo=$?
        else
            printf 'bash: %s: comando não encontrado\n' "$1" >&2
        fi
        compgen -c 2>/dev/null | command nexus --sugerir "$1" >&2
        return $codigo
    }

    _NEXUS_CNF_OK=1
fi