#!/usr/bin/env bash
# One-time setup for the blog API project on macOS.
set -euo pipefail
cd "$(dirname "$0")"

echo "1/4 Checking Python..."
PY=$(command -v python3 || true)
[ -n "$PY" ] || { echo "python3 not found."; exit 1; }
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || { echo "Need Python 3.10 or newer. You have: $("$PY" --version)"; exit 1; }
"$PY" --version

echo "2/4 Creating the virtual environment and installing packages..."
"$PY" -m venv .venv
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo "3/4 Checking MySQL..."
if ! command -v mysql >/dev/null 2>&1; then
  command -v brew >/dev/null 2>&1 || { echo "Homebrew not found. Install it from https://brew.sh and run this script again."; exit 1; }
  brew install mysql
fi
if command -v brew >/dev/null 2>&1; then brew services start mysql || true; fi
for i in $(seq 1 30); do
  mysqladmin -u root ping >/dev/null 2>&1 && break
  sleep 1
done
mysqladmin -u root ping >/dev/null 2>&1 || { echo "MySQL does not answer as root. Send me this message."; exit 1; }

echo "4/4 Creating the database and the app user..."
if [ -f .env ]; then
  DB_PASSWORD=$(grep '^DB_PASSWORD=' .env | cut -d= -f2)
else
  DB_PASSWORD=$(openssl rand -hex 16)
  cat > .env <<ENVEOF
DB_USER=blog_user
DB_PASSWORD=${DB_PASSWORD}
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=blog
DATABASE_URL=mysql+pymysql://blog_user:${DB_PASSWORD}@127.0.0.1:3306/blog
ENVEOF
fi
mysql -u root <<SQL
CREATE DATABASE IF NOT EXISTS blog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'blog_user'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER 'blog_user'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON blog.* TO 'blog_user'@'localhost';
FLUSH PRIVILEGES;
SQL

echo "Testing the database connection from Python..."
set -a; source .env; set +a
python - <<'PYEOF'
import os
from sqlalchemy import create_engine, text
with create_engine(os.environ["DATABASE_URL"]).connect() as c:
    print("Database answers, MySQL version:", c.execute(text("SELECT VERSION()")).scalar())
PYEOF

echo
echo "Done. Start working with:"
echo "  cd $(pwd) && source .venv/bin/activate && uvicorn main:app --reload"
