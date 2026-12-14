#!/usr/bin/env python3
"""DG Nexus - núcleo (v0.3)
Procura respostas na base de conhecimento (pasta base/), tudo local e offline."""

import difflib
import glob
import json
import os
import re
import shlex
import subprocess
import sys
import unicodedata

VERSAO = "0.3"

PASTA_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "base")

PALAVRAS_IGNORADAS = {
    "como", "de", "do", "da", "dos", "das", "para", "pra", "o", "a", "os", "as",
    "um", "uma", "que", "em", "no", "na", "nos", "nas", "eu", "meu", "minha",
    "quero", "preciso", "posso", "fazer", "e", "ou", "por", "com", "se", "qual", "quais",
}

CODIGOS_SAIDA = {
    1: "erro geral: o comando não conseguiu fazer o que foi pedido",
    2: "uso incorreto do comando, ou arquivo não encontrado",
    126: "o arquivo existe, mas não pode ser executado (falta permissão: chmod +x)",
    127: "comando não encontrado",
    130: "interrompido por você com Ctrl+C",
    137: "encerrado à força (kill -9) ou por falta de memória",
    139: "falha de segmentação: o programa travou por um bug",
}

USA_COR = sys.stdout.isatty()


def cor(texto, codigo):
    return f"\033[{codigo}m{texto}\033[0m" if USA_COR else texto


def negrito(texto):
    return cor(texto, "1")


def amarelo(texto):
    return cor(texto, "33")


def ciano(texto):
    return cor(texto, "36")


# ---------- Tratamento de texto ----------

def normalizar(texto):
    """minúsculas, sem acento, só letras e números."""
    texto = unicodedata.normalize("NFD", str(texto).lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def palavras(texto):
    return [p for p in normalizar(texto).split() if p]


# ---------- Base de conhecimento ----------

def carregar_base():
    entradas = []
    arquivos = sorted(glob.glob(os.path.join(PASTA_BASE, "*.json")))

    if not arquivos:
        print("⚠️  A base de conhecimento está vazia (pasta base/ sem arquivos .json).")
        return entradas

    for arquivo in arquivos:
        try:
            with open(arquivo, encoding="utf-8") as f:
                dados = json.load(f)
        except (json.JSONDecodeError, OSError) as erro:
            print(f"⚠️  Não consegui ler {os.path.basename(arquivo)}: {erro}")
            continue

        for e in dados:
            titulo = e.get("nome") or e.get("titulo") or ""
            texto_busca = " ".join([titulo, e.get("resumo", ""), " ".join(e.get("tags", []))])
            e["_tags"] = [t for t in (normalizar(t) for t in e.get("tags", [])) if t]
            e["_palavras"] = set(palavras(texto_busca))
            entradas.append(e)

    return entradas


def carregar_erros():
    erros = []
    for arquivo in sorted(glob.glob(os.path.join(PASTA_BASE, "erros", "*.json"))):
        try:
            with open(arquivo, encoding="utf-8") as f:
                dados = json.load(f)
        except (json.JSONDecodeError, OSError) as erro:
            print(f"⚠️  Não consegui ler {os.path.basename(arquivo)}: {erro}")
            continue

        for e in dados:
            e["_padroes"] = [p for p in (normalizar(p) for p in e.get("padroes", [])) if p]
            erros.append(e)
    return erros


# ---------- Busca ----------

def pontuar(entrada, tokens, consulta):
    pontos = 0.0
    consulta_pad = f" {consulta} "

    # frase da etiqueta aparece inteira na pergunta: ponto forte
    for tag in entrada["_tags"]:
        if f" {tag} " in consulta_pad:
            pontos += 3

    # o nome do comando aparece na pergunta: ponto forte
    nome = normalizar(entrada.get("nome", ""))
    if nome and f" {nome} " in consulta_pad:
        pontos += 3

    # palavras soltas (com tolerância a erro de digitação)
    for token in tokens:
        if token in entrada["_palavras"]:
            pontos += 1
        elif len(token) >= 4 and difflib.get_close_matches(token, entrada["_palavras"], n=1, cutoff=0.85):
            pontos += 0.5

    return pontos


def buscar(pergunta, entradas):
    consulta = normalizar(pergunta)
    tokens = [p for p in consulta.split() if p not in PALAVRAS_IGNORADAS]
    if not tokens:
        return []

    resultados = []
    for e in entradas:
        pts = pontuar(e, tokens, consulta)
        if pts >= 2:
            if not e.get("nome"):  # tarefas ("como fazer X") ganham um empurrãozinho
                pts += 1
            resultados.append((pts, e))

    resultados.sort(key=lambda r: r[0], reverse=True)
    return resultados[:3]


def achar_erros(texto, erros):
    texto_pad = f" {normalizar(texto)} "
    achados = []
    for e in erros:
        if any(f" {p} " in texto_pad for p in e["_padroes"]):
            achados.append(e)
    return achados


# ---------- Exibição ----------

def mostrar_comando(e):
    print()
    print(f"📌 {negrito(e['nome'])} - {e.get('resumo', '')}")

    if e.get("formas"):
        print("\n   Formas de usar:")
        largura = max(len(uso) for uso, _ in e["formas"])
        for uso, explicacao in e["formas"]:
            print(f"   • {ciano(uso.ljust(largura))}  → {explicacao}")

    if e.get("exemplos"):
        print("\n   Exemplos:")
        for ex in e["exemplos"]:
            print(f"   $ {ex}")

    if e.get("perigo"):
        print(f"\n   ⚠️  {amarelo(e['perigo'])}")
    print()


def mostrar_tarefa(e):
    print()
    print(f"🛠️  {negrito(e['titulo'])}")
    if e.get("resumo"):
        print(f"   {e['resumo']}")

    if e.get("comandos"):
        print("\n   Comandos:")
        largura = max(len(c) for c, _ in e["comandos"])
        for comando, explicacao in e["comandos"]:
            print(f"   $ {ciano(comando.ljust(largura))}  → {explicacao}")

    if e.get("dica"):
        print(f"\n   💡 {e['dica']}")
    if e.get("perigo"):
        print(f"\n   ⚠️  {amarelo(e['perigo'])}")
    print()


def mostrar(e):
    if e.get("nome"):
        mostrar_comando(e)
    else:
        mostrar_tarefa(e)


def mostrar_erro(e, comando="", completo=""):
    def sub(texto):
        return (texto.replace("{comando_completo}", completo or "comando")
                     .replace("{comando}", comando or "comando"))

    print()
    print(f"🔎 {negrito(e['titulo'])}")
    print(f"   {sub(e['explicacao'])}")

    if e.get("solucoes"):
        print("\n   O que fazer:")
        largura = max(len(sub(c)) for c, _ in e["solucoes"])
        for comando_sol, explicacao in e["solucoes"]:
            print(f"   $ {ciano(sub(comando_sol).ljust(largura))}  → {sub(explicacao)}")

    if e.get("perigo"):
        print(f"\n   ⚠️  {amarelo(e['perigo'])}")
    print()


# ---------- Comandos do Nexus ----------

def cmd_como(pergunta, entradas):
    resultados = buscar(pergunta, entradas)

    if not resultados:
        print("\n🤔 Ainda não tenho uma resposta pra isso na minha base.")
        print("   Tente com outras palavras, por exemplo:")
        print("   nexus como ver espaço em disco")
        print("   nexus como apagar uma pasta\n")
        return

    mostrar(resultados[0][1])

    outros = resultados[1:]
    if outros:
        print("   Talvez também te ajude:")
        for _, e in outros:
            print(f"   - {e.get('nome') or e.get('titulo')}")
        print()


def descricao_do_sistema(nome):
    """Plano B: pergunta ao próprio Linux (whatis) quando o comando não está na base."""
    if not re.match(r"^[A-Za-z0-9._+][A-Za-z0-9._+-]*$", nome):
        return ""
    try:
        r = subprocess.run(["whatis", nome], capture_output=True, text=True, timeout=5)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def cmd_oque(nome, entradas):
    alvo = normalizar(nome)

    for e in entradas:
        if e.get("nome") and normalizar(e["nome"]) == alvo:
            mostrar(e)
            return

    nomes = [e["nome"] for e in entradas if e.get("nome")]
    parecidos = difflib.get_close_matches(nome.lower(), nomes, n=3, cutoff=0.6)
    if parecidos:
        print(f"\n🤔 Não achei '{nome}'. Você quis dizer: {', '.join(parecidos)}?\n")
        return

    desc = descricao_do_sistema(nome)
    if desc:
        print("\nℹ️  Esse comando ainda não está na minha base, mas o sistema diz:")
        print(f"   {desc}\n")
    else:
        print(f"\n🤔 Não conheço '{nome}' ainda. Confira se digitou certo.\n")


def explicar_erro(texto, comando="", completo=""):
    achados = achar_erros(texto, carregar_erros())[:2]
    if not achados:
        return False

    print("\n💡 Nexus: entendi o que aconteceu")
    for e in achados:
        mostrar_erro(e, comando, completo)
    return True


def cmd_erro_texto(texto):
    if not explicar_erro(texto):
        print("\n🤔 Ainda não reconheço esse erro.")
        print("   Tente colar só a frase principal, por exemplo: Permission denied\n")


def cmd_erro_comando(args):
    """Chamado pelo nx: args = [codigo, arquivo_com_o_erro, comando...]"""
    if len(args) < 2:
        return
    try:
        codigo = int(args[0])
    except ValueError:
        return

    nomes = args[2:]
    # tira o 'sudo' do começo, mas só se vier mais alguma coisa depois dele
    if len(nomes) > 1 and nomes[0] == "sudo":
        nomes = nomes[1:]

    comando = os.path.basename(nomes[0]) if nomes else ""
    completo = shlex.join(nomes) if nomes else ""

    try:
        with open(args[1], encoding="utf-8", errors="replace") as f:
            texto = f.read()[-20000:]
    except OSError:
        texto = ""

    if explicar_erro(texto, comando, completo):
        return

    descricao = CODIGOS_SAIDA.get(codigo)
    if descricao:
        print(f"\n💡 Nexus: o comando terminou com código {codigo} → {descricao}\n")
    else:
        print(f"\n💡 Nexus: o comando terminou com erro (código {codigo}), mas ainda não conheço esse erro.\n")
def cmd_sugerir(nome):
    """Chamado pelo terminal quando um comando não existe.
    Recebe a lista de comandos válidos pela entrada padrão."""
    if sys.stdin.isatty() or not nome:
        return

    candidatos = sorted({linha.strip() for linha in sys.stdin if linha.strip()})
    trocas = [c for c in candidatos
              if c != nome and len(c) == len(nome) and sorted(c) == sorted(nome)]
    parecidos = difflib.get_close_matches(nome, candidatos, n=3, cutoff=0.75)

    sugestoes = []
    for c in trocas + parecidos:
        if c != nome and c not in sugestoes:
            sugestoes.append(c)

    if sugestoes:
        print(f"💡 Nexus: você quis dizer: {', '.join(sugestoes[:3])}?")


def cmd_ultimo(entradas):
    """Explica o último comando da sessão (dados enviados pela função nexus do terminal)."""
    cmd = os.environ.get("NEXUS_ULTIMO_CMD", "").strip()
    if not cmd:
        print("\n💡 Nexus: ainda não tenho nenhum comando para explicar nesta sessão.\n")
        return

    try:
        codigo = int(os.environ.get("NEXUS_ULTIMO_COD", ""))
    except ValueError:
        codigo = None

    print(f"\n💡 Nexus: o último comando foi:\n   $ {negrito(cmd)}")

    if codigo == 0:
        print("\n   Ele terminou sem erro (código 0).\n")
        return

    descricao = CODIGOS_SAIDA.get(codigo)
    if descricao:
        print(f"\n   Terminou com o código {codigo} → {descricao}.")
    else:
        print(f"\n   Terminou com o código {codigo} (algum erro aconteceu).")

    try:
        partes = shlex.split(cmd)
    except ValueError:
        partes = cmd.split()
    if len(partes) > 1 and partes[0] == "sudo":
        partes = partes[1:]
    nome = os.path.basename(partes[0]) if partes else ""

    for e in entradas:
        if e.get("nome") and e["nome"] == nome:
            print(f"\n   Sobre o comando {negrito(nome)}: {e.get('resumo', '')}")
            print(f"   Veja as formas de usar com:  nexus o-que {nome}")
            break

    print("\n   Para ver o erro explicado, rode o comando de novo com nx na frente:")
    print(f"   $ nx {cmd}")
    print(f"   {amarelo('Só repita se for seguro rodar o comando duas vezes.')}\n")


def cmd_desinstalar():
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "uninstall.sh")
    if not os.path.isfile(script):
        print("\n⚠️  Não achei o uninstall.sh.\n")
        return
    os.execvp("bash", ["bash", script])

# ---------- Telas ----------

def linha():
    return "=" * 40


def ajuda_curta():
    exemplo_erro = 'nexus erro "texto do erro"'
    print(f"""
{linha()}
  {negrito('DG Nexus')} v{VERSAO}
  Assistente de terminal - Delgobo
{linha()}

  Pergunte em português. Funciona 100% offline.

  {ciano('nexus como <pergunta>')}   ex: nexus como ver espaço em disco
  {ciano('nexus o-que <comando>')}   ex: nexus o-que chmod
  {ciano(exemplo_erro)}   explica uma mensagem de erro
  {ciano('nx <comando>')}            roda o comando e explica se der erro
  {ciano('nexus ajuda')}             tutorial para iniciantes
""")


PAGINAS_TUTORIAL = [
    ("Bem-vindo ao DG Nexus 👋", [
        "O Nexus é um assistente que mora no seu terminal.",
        "Você pergunta em português e ele mostra os comandos certos,",
        "explicados de um jeito simples.",
        "",
        "Ele não usa internet e não envia nada para lugar nenhum:",
        "tudo fica no seu computador.",
    ]),
    ("Perguntar como fazer algo", [
        "Use o  nexus como  seguido da sua pergunta:",
        "",
        f"  {ciano('nexus como ver espaço em disco')}",
        f"  {ciano('nexus como apagar uma pasta')}",
        f"  {ciano('nexus como instalar um programa')}",
        "",
        "Escreva do seu jeito. Ele procura as palavras principais.",
    ]),
    ("Entender um comando", [
        "Use o  nexus o-que  seguido do nome do comando:",
        "",
        f"  {ciano('nexus o-que ls')}",
        f"  {ciano('nexus o-que chmod')}",
        "",
        "Ele mostra as formas de usar, exemplos e avisos.",
    ]),
    ("Quando um comando dá erro", [
        "Coloque  nx  na frente do comando. Ele roda normalmente e,",
        "se der erro, explica o que aconteceu e como resolver:",
        "",
        f"  {ciano('nx cat arquivo-que-nao-existe.txt')}",
        "",
        "Também dá para copiar a mensagem de erro e perguntar:",
        "",
        f"  {ciano('nexus erro \"Permission denied\"')}",
    ]),
    ("Sobre os avisos ⚠️", [
        "Quando um comando pode causar estrago (apagar arquivos,",
        "mudar permissões, mexer no sistema), o Nexus mostra um",
        f"aviso em {amarelo('amarelo')}. Leia antes de rodar o comando.",
        "",
        "Nunca copie e cole comandos com sudo de lugares em que",
        "você não confia.",
    ]),
]


def cmd_ajuda():
    total = len(PAGINAS_TUTORIAL)
    for i, (titulo, linhas) in enumerate(PAGINAS_TUTORIAL, 1):
        print()
        print(linha())
        print(f"  {negrito(titulo)}   ({i}/{total})")
        print(linha())
        print()
        for texto in linhas:
            print(f"  {texto}")
        print()
        if i < total:
            try:
                input("  Pressione ENTER para continuar (Ctrl+C para sair)... ")
            except (EOFError, KeyboardInterrupt):
                print()
                return


def main():
    args = sys.argv[1:]
    if not args:
        ajuda_curta()
        return

    comando = args[0].lower()
    resto = " ".join(args[1:]).strip()

    if comando in ("ajuda", "--help", "-h", "help"):
        cmd_ajuda()
        return

    if comando in ("--versao", "-v", "versao"):
        print(f"DG Nexus v{VERSAO}")
        return

    if comando == "--erro":  # usado pelo nx
        cmd_erro_comando(args[1:])
        return

    if comando == "--sugerir":  # usado pelo terminal (comando não encontrado)
        cmd_sugerir(args[1] if len(args) > 1 else "")
        return

    if comando == "desinstalar":
        cmd_desinstalar()
        return

    if comando == "erro":
        if resto:
            cmd_erro_texto(resto)
        else:
            exemplo_erro = 'nexus erro "texto do erro"'
            print(f"""
  Para entender um erro:

  {ciano('nx <comando>')}   roda o comando e explica se der erro
  {ciano(exemplo_erro)}   explica uma mensagem que você copiou
""")
        return

    entradas = carregar_base()
    if not entradas:
        return

    if comando == "--ultimo":  # usado pelo terminal (nexus erro)
        cmd_ultimo(entradas)
        return

    if comando == "como":
        if not resto:
            ajuda_curta()
        else:
            cmd_como(resto, entradas)
    elif comando in ("o-que", "oque"):
        if not resto:
            ajuda_curta()
        else:
            cmd_oque(resto.split()[0], entradas)
    else:
        cmd_como(" ".join(args), entradas)


if __name__ == "__main__":
    main()