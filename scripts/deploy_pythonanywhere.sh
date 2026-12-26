#!/usr/bin/env bash
#
# Publishes the latest version of the main branch on PythonAnywhere.
#
# Usage, in a PythonAnywhere Bash console:
#
#     ~/ReflectionLossWeb/scripts/deploy_pythonanywhere.sh
#
# Steps:
#   1. downloads main from GitHub (git pull, only fast-forwards);
#   2. installs the dependencies, if requirements.txt changed;
#   3. checks that the application loads without errors;
#   4. reloads the site by touching the WSGI file.
#
# If step 3 fails, the site is not reloaded and keeps running the version
# that was already live.
#
# Optional variables (the defaults follow the README step by step):
#   VIRTUALENV    virtualenv folder (default: ~/.virtualenvs/reflectionloss)
#   WSGI_FILE     the site's WSGI file
#                 (default: /var/www/<user>_pythonanywhere_com_wsgi.py)
#   BRANCH        published branch (default: main)

set -euo pipefail

PROJECT_FOLDER="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VIRTUALENV="${VIRTUALENV:-$HOME/.virtualenvs/reflectionloss}"
WSGI_FILE="${WSGI_FILE:-/var/www/${USER}_pythonanywhere_com_wsgi.py}"
BRANCH="${BRANCH:-main}"

fail() {
    echo "ERROR: $*" >&2
    exit 1
}

cd "$PROJECT_FOLDER"

[ -x "$VIRTUALENV/bin/python" ] \
    || fail "virtualenv not found at $VIRTUALENV (set VIRTUALENV)."
[ -f "$WSGI_FILE" ] \
    || fail "WSGI file not found at $WSGI_FILE (set WSGI_FILE)."
[ -f .env ] \
    || fail ".env file not found in $PROJECT_FOLDER (see the README)."

echo "==> Downloading the $BRANCH branch from GitHub"
previous_version="$(git rev-parse HEAD)"
git pull --ff-only origin "$BRANCH"
new_version="$(git rev-parse HEAD)"

if [ "$previous_version" = "$new_version" ]; then
    echo "    No changes: already at version $(git rev-parse --short HEAD)."
else
    echo "    Published changes:"
    git log --oneline "$previous_version..$new_version" | sed 's/^/      /'
fi

if [ "$previous_version" != "$new_version" ] \
    && ! git diff --quiet "$previous_version" "$new_version" -- requirements.txt; then
    echo "==> requirements.txt changed: installing dependencies"
    "$VIRTUALENV/bin/pip" install --quiet -r requirements.txt
else
    echo "==> Dependencies unchanged"
fi

echo "==> Checking that the application loads"
"$VIRTUALENV/bin/python" -c "from src.app import create_app; create_app()" \
    > /dev/null \
    || fail "the application did not load; the site was NOT reloaded."

echo "==> Reloading the site"
touch "$WSGI_FILE"

echo "Done: version $(git rev-parse --short HEAD) published."
