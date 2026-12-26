#!/usr/bin/env bash
#
# Publica no PythonAnywhere a versão mais recente do branch main.
#
# Uso, num console Bash do PythonAnywhere:
#
#     ~/ReflectionLossWeb/scripts/publicar_pythonanywhere.sh
#
# Passos:
#   1. baixa o main do GitHub (git pull, só avança se não houver conflito);
#   2. instala as dependências, se o requirements.txt mudou;
#   3. confere se a aplicação carrega sem erro;
#   4. recarrega o site, tocando o arquivo WSGI.
#
# Se o passo 3 falhar, o site não é recarregado e continua com a versão que
# já estava em execução.
#
# Variáveis opcionais (os padrões seguem o passo a passo do README):
#   VIRTUALENV    pasta do virtualenv (padrão: ~/.virtualenvs/reflectionloss)
#   ARQUIVO_WSGI  arquivo WSGI do site
#                 (padrão: /var/www/<usuário>_pythonanywhere_com_wsgi.py)
#   BRANCH        branch publicado (padrão: main)

set -euo pipefail

PASTA_PROJETO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VIRTUALENV="${VIRTUALENV:-$HOME/.virtualenvs/reflectionloss}"
ARQUIVO_WSGI="${ARQUIVO_WSGI:-/var/www/${USER}_pythonanywhere_com_wsgi.py}"
BRANCH="${BRANCH:-main}"

erro() {
    echo "ERRO: $*" >&2
    exit 1
}

cd "$PASTA_PROJETO"

[ -x "$VIRTUALENV/bin/python" ] \
    || erro "virtualenv não encontrado em $VIRTUALENV (defina VIRTUALENV)."
[ -f "$ARQUIVO_WSGI" ] \
    || erro "arquivo WSGI não encontrado em $ARQUIVO_WSGI (defina ARQUIVO_WSGI)."
[ -f .env ] \
    || erro "arquivo .env não encontrado em $PASTA_PROJETO (veja o README)."

echo "==> Baixando o branch $BRANCH do GitHub"
versao_anterior="$(git rev-parse HEAD)"
git pull --ff-only origin "$BRANCH"
versao_nova="$(git rev-parse HEAD)"

if [ "$versao_anterior" = "$versao_nova" ]; then
    echo "    Nenhuma alteração: já estava na versão $(git rev-parse --short HEAD)."
else
    echo "    Alterações publicadas:"
    git log --oneline "$versao_anterior..$versao_nova" | sed 's/^/      /'
fi

if [ "$versao_anterior" != "$versao_nova" ] \
    && ! git diff --quiet "$versao_anterior" "$versao_nova" -- requirements.txt; then
    echo "==> requirements.txt mudou: instalando dependências"
    "$VIRTUALENV/bin/pip" install --quiet -r requirements.txt
else
    echo "==> Dependências sem alteração"
fi

echo "==> Conferindo se a aplicação carrega"
"$VIRTUALENV/bin/python" -c "from src.app import create_app; create_app()" \
    > /dev/null \
    || erro "a aplicação não carregou; o site NÃO foi recarregado."

echo "==> Recarregando o site"
touch "$ARQUIVO_WSGI"

echo "Pronto: versão $(git rev-parse --short HEAD) publicada."
