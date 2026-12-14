# DG Nexus

**Assistente de terminal para Linux. Pergunte em português, entenda seus erros. 100% offline.**

Desenvolvido pela **Delgobo**: tecnologia, privacidade e segurança digital.

---

## O que é o DG Nexus?

O DG Nexus é um assistente que mora no seu terminal. Você pergunta em português
("como ver espaço em disco?") e ele mostra os comandos certos, explicados de um
jeito simples, com exemplos e avisos de segurança quando o comando é perigoso.

Quando um comando dá erro, o Nexus avisa discretamente e explica o que aconteceu
e como resolver. Se você errar o nome de um comando, ele sugere o certo.

Ele foi feito para quem está aprendendo Linux, mas também serve para quem já
conhece e só quer lembrar a opção certa de um comando sem abrir o manual.

**Não é uma IA.** O Nexus usa uma base de conhecimento escrita à mão, com uma
busca por palavras-chave. Isso o torna rápido, previsível, leve e totalmente
local. O que ele responde é o que está na base, sem inventar nada.

## Destaques

- **Pergunte em português:** `nexus como apagar uma pasta`
- **Entenda qualquer comando:** `nexus o-que chmod`, com todas as formas de uso
- **Explicação de erros:** `nx cat arquivo.txt` roda o comando e, se der erro, explica
- **Avisos de perigo:** comandos como `rm`, `chmod -R` e `kill -9` vêm com alerta ⚠️
- **Integrado ao terminal:** instala uma vez e fica disponível em qualquer terminal novo
- **100% offline:** não usa internet, não coleta e não envia nenhum dado
- **Instalação reversível:** só mexe na sua pasta pessoal, com backup e desinstalador

## Exemplo

```
$ nexus como ver espaço em disco

🛠️  Ver o espaço livre no disco
   mostra quanto espaço já foi usado e quanto ainda tem livre

   Comandos:
   $ df -h    → espaço usado e livre de cada disco/partição
   $ df -h /  → só o disco principal do sistema

   💡 A coluna 'Disp' é o espaço livre e 'Uso%' mostra o quanto já está ocupado.
```

```
$ nx ls /root
ls: não foi possível abrir o diretório '/root': Permissão negada

💡 Nexus: entendi o que aconteceu

🔎 Permissão negada
   O sistema bloqueou a ação porque você não tem permissão para isso nesse arquivo ou pasta.

   O que fazer:
   $ ls -l caminho     → veja de quem é o arquivo e quais permissões ele tem
   $ chmod +x arquivo  → se era um script ou programa que você queria executar
   $ sudo ls /root     → só se você entende o que o comando faz e confia nele

   ⚠️  Não use sudo só para 'fazer funcionar': entenda primeiro por que foi negado.
```

## Requisitos

- Linux com **Bash** (desenvolvido e testado no Linux Mint, base Ubuntu 24.04)
- **Python 3.8** ou superior (já vem na maioria das distribuições)
- Não precisa de `sudo` para instalar nem para usar

## Instalação

```bash
git clone https://github.com/DelgoboOficial/dg-nexus.git
cd dg-nexus
bash install.sh
```

O instalador explica o que vai fazer e pede confirmação antes de qualquer
alteração. Depois, **abra um terminal novo** (o terminal aberto não relê a
configuração) e teste:

```bash
nexus
nexus como ver espaço em disco
```

### O que o instalador faz

| Ação | Onde |
|------|------|
| Copia o Nexus | `~/.local/share/dg-nexus` |
| Cria os comandos `nexus` e `nx` | `~/.local/bin` |
| Faz backup do seu `.bashrc` | `~/.bashrc.dgnexus-backup-DATA-HORA` |
| Adiciona um bloco marcado no final do `.bashrc` | `~/.bashrc` |

O bloco no `.bashrc` fica entre as marcas `# >>> DG Nexus >>>` e `# <<< DG Nexus <<<`,
e é só ele que o desinstalador remove. O instalador não usa `sudo`, não altera
arquivos do sistema e não usa a internet. Ele também se recusa a sobrescrever
qualquer arquivo seu que não seja do Nexus.

### Testar sem instalar

Quer experimentar antes? Este comando abre um terminal temporário com o Nexus
ativo, sem alterar o seu `.bashrc`. Para sair, digite `exit`:

```bash
chmod +x bin/nexus bin/nx
HISTFILE=/dev/null PATH="$PWD/bin:$PATH" bash --rcfile shell/nexus.bash -i
```

## Como usar

| Comando | O que faz |
|---------|-----------|
| `nexus como <pergunta>` | Responde como fazer algo. Ex.: `nexus como instalar um programa` |
| `nexus o-que <comando>` | Explica um comando, com formas de uso e exemplos. Ex.: `nexus o-que ls` |
| `nx <comando>` | Roda o comando normalmente e, se der erro, explica o que aconteceu |
| `nexus erro` | Explica o último comando que você rodou (código de saída) |
| `nexus erro "texto"` | Explica uma mensagem de erro que você copiou. Ex.: `nexus erro "Permission denied"` |
| `nexus ajuda` | Tutorial para iniciantes, passo a passo |
| `nexus --versao` | Mostra a versão |
| `nexus desinstalar` | Remove o Nexus (veja abaixo) |

Dá para perguntar do seu jeito. Estas perguntas funcionam, por exemplo:

```bash
nexus como apagar uma pasta
nexus meu pc está lento
nexus como descobrir meu ip
nexus tornar um script executável
```

### `nexus` ou `nx`?

- **`nexus`** vai na frente de uma **pergunta**.
- **`nx`** vai na frente de um **comando que você quer executar**.

O `nx` é ideal para comandos rápidos (`cat`, `ls`, `cp`, `apt`...). Evite usá-lo
com programas interativos, como `nano` ou `htop`.

### Funciona sozinho

Depois de instalado, sem você digitar nada:

- **Aviso de erro:** quando um comando falha, aparece uma linha cinza discreta:
  `💡 Nexus: deu erro (código 2). Digite "nexus erro" pra entender.`
  O aviso não aparece em Ctrl+C, nem quando o `grep` simplesmente não acha nada.
- **Você quis dizer...?** Se você digitar `gti status`, o Nexus sugere `git`,
  somando-se ao aviso que o próprio sistema já dá.

Para desligar os avisos de erro, coloque `export NEXUS_AVISOS=0` no seu `.bashrc`.

## O que a base cobre

Na versão atual: **28 comandos**, **20 tarefas** do dia a dia e **18 erros comuns**.

| Área | Exemplos |
|------|----------|
| Arquivos e pastas | `ls`, `cd`, `pwd`, `mkdir`, `cp`, `mv`, `rm`, `touch`, `cat`, `find` |
| Permissões e usuários | `chmod`, `chown`, `sudo`, `whoami`, "Permissão negada", entender `rwx` |
| Rede | `ping`, `ip`, `ss`, `curl`, `wget`, descobrir o IP, testar a internet, portas abertas |
| Pacotes | `apt`, `dpkg`, instalar, atualizar e desinstalar programas, instalar `.deb` |
| Texto | `grep`, `nano`, `head`, `tail`, procurar texto dentro de arquivos |
| Processos e sistema | `ps`, `top`, `kill`, programa travado, PC lento, uso de memória, versão do Linux |
| Disco | espaço livre, tamanho de pastas, achar os maiores arquivos |
| Erros | permissão negada, arquivo não encontrado, comando não encontrado, disco cheio, DNS, `apt` bloqueado e mais |

A base é um conjunto de arquivos de texto (JSON) e cresce a cada versão.

## Como funciona por dentro

1. **Comando `nexus`** (Bash) é só um lançador. Ele chama o programa principal em Python.
2. **`core/buscar.py`** (Python) carrega a base de conhecimento e procura a melhor resposta:
   - ignora acentos e maiúsculas;
   - dá mais peso quando uma frase da etiqueta aparece inteira na pergunta;
   - tolera pequenos erros de digitação;
   - dá preferência ao passo a passo quando a pergunta é do tipo "como fazer";
   - se não tem certeza, mostra outras sugestões em vez de errar;
   - para comandos que não estão na base, consulta o `whatis` do próprio sistema.
3. **`shell/nexus.bash`** é carregado pelo seu `.bashrc` e dá o aviso de erro e a
   sugestão de comandos.
4. **`nx`** roda o comando guardando uma cópia da mensagem de erro para o Nexus ler.

O Nexus nunca executa sozinho o último comando que você digitou, nem comandos
vindos da base. Ele só mostra o que fazer.

## Privacidade e segurança

- Funciona **100% offline**: nenhuma conexão de rede é feita pelo programa.
- **Não coleta nem envia dados.** Nenhum histórico é guardado.
- Instala só no seu usuário, **sem `sudo`**.
- O instalador faz **backup do `.bashrc`** antes de alterá-lo.
- Tudo o que ele cria pode ser removido com um comando.
- O código é pequeno e legível: você pode conferir tudo antes de instalar.

## Atualizando

O Nexus instalado usa uma cópia dos arquivos. Depois de baixar uma versão nova
(ou de editar a base), rode `bash install.sh` de novo. Ele substitui a versão
antiga sem duplicar nada.

## Desinstalação

```bash
nexus desinstalar
```

(ou `bash uninstall.sh`, dentro da pasta do projeto). Ele remove o bloco do
`.bashrc` (com backup), os comandos `nexus` e `nx` e a pasta
`~/.local/share/dg-nexus`. A pasta do projeto que você baixou não é apagada.

Se algo der errado com o terminal, `bash --norc` abre um terminal sem carregar o
`.bashrc`, e dá para desfazer dali. Os backups ficam em `~/.bashrc.dgnexus-backup-*`.

## Limitações

- A integração com o terminal funciona só com **Bash** (o padrão do Linux Mint e Ubuntu). Zsh ainda não.
- O Nexus responde **só o que está na base**. Perguntas fora dela recebem "ainda não tenho uma resposta" (sem inventar).
- O `nx` não funciona com apelidos (`alias`) nem com comandos internos do terminal (como `cd`), e deve ser evitado em programas interativos.
- A base está em português e é focada em distribuições baseadas em Debian/Ubuntu (por exemplo, o `apt`).
- O aviso automático não consegue impedir um comando perigoso já digitado: ele explica erros e responde perguntas.

## Contribuindo com a base

A base fica na pasta `base/`, em arquivos JSON. Há três tipos de entrada.

**Comando**: usado por `nexus o-que <comando>`

```json
{
  "nome": "pwd",
  "resumo": "mostra em qual pasta você está agora",
  "formas": [
    ["pwd", "mostra o caminho completo da pasta atual"]
  ],
  "exemplos": ["pwd"],
  "perigo": "",
  "tags": ["onde estou", "pasta atual", "qual pasta"]
}
```

**Tarefa**: usada por `nexus como ...`

```json
{
  "titulo": "Ver o espaço livre no disco",
  "resumo": "mostra quanto espaço já foi usado e quanto ainda tem livre",
  "comandos": [
    ["df -h", "espaço usado e livre de cada disco/partição"]
  ],
  "dica": "A coluna 'Disp' é o espaço livre.",
  "perigo": "",
  "tags": ["espaco em disco", "disco cheio", "quanto espaco tenho"]
}
```

**Erro** (em `base/erros/`): usado por `nx` e `nexus erro`

```json
{
  "titulo": "Permissão negada",
  "padroes": ["permission denied", "permissao negada"],
  "explicacao": "O sistema bloqueou a ação porque você não tem permissão.",
  "solucoes": [
    ["ls -l caminho", "veja de quem é o arquivo e as permissões"]
  ],
  "perigo": ""
}
```

Dicas:

- Escreva as **etiquetas** (`tags`) do jeito que as pessoas perguntam, sem acento.
- Preencha o campo `perigo` sempre que o comando puder apagar dados, mudar permissões ou afetar o sistema.
- Dentro dos textos, use aspas simples (`'`) para não precisar escapar nada.
- Confira o arquivo antes de testar:

```bash
python3 -m json.tool base/seu_arquivo.json > /dev/null && echo "OK"
```

## Estrutura do projeto

```
dg-nexus/
├── install.sh
├── uninstall.sh
├── README.md
├── LICENSE
├── bin/
│   ├── nexus            # comando principal
│   └── nx               # roda o comando e explica erros
├── core/
│   └── buscar.py        # motor de busca e telas
├── shell/
│   └── nexus.bash       # integração com o Bash (aviso de erro, sugestões)
└── base/
    ├── comandos_*.json  # comandos
    ├── tarefas_*.json   # "como fazer..."
    └── erros/           # mensagens de erro
```

## Roadmap

Ideias para as próximas versões:

- Mais comandos e tarefas (compactação, serviços do sistema, usuários, Git, Docker)
- Integração com **zsh**
- Modo opcional que mostra a explicação do Nexus no lugar da mensagem original de erro
- Um "cérebro" de IA local e opcional, mantendo a mesma interface

## Sobre a Delgobo

A Delgobo é uma empresa de tecnologia focada em segurança digital, privacidade e
controle total do seu sistema, tudo o que as grandes empresas não oferecem.

Outros projetos da Delgobo: **DG Spectra** (auditoria e hardening de Linux) e
**DG Shadow** (limpeza de rastros e privacidade).

## Licença

Distribuído sob a licença MIT. Veja o arquivo `LICENSE`.