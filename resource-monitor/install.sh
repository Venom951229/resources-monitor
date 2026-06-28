#!/usr/bin/env bash
set -euo pipefail

APP_NAME="resource-monitor"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/.local/share/$APP_NAME"
AUTOSTART_DIR="$HOME/.config/autostart"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"

echo "==> Monitor de Recursos — Instalación"
echo ""

# ── Dependencias ──────────────────────────────────────────────────────────
echo "[1/4] Verificando dependencias…"
MISSING=()
python3 -c "import psutil" 2>/dev/null || MISSING+=("python3-psutil")
python3 -c "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk" 2>/dev/null || MISSING+=("python3-gobject")
python3 -c "import gi; gi.require_version('Gdk', '3.0'); from gi.repository import Gdk" 2>/dev/null || MISSING+=("python3-gobject (Gdk)")

if command -v dnf &>/dev/null; then
    if [ ${#MISSING[@]} -gt 0 ]; then
        echo "   Instalando: ${MISSING[*]}"
        sudo dnf install -y "${MISSING[@]}" 2>/dev/null || {
            echo "   Intentando con nombres alternativos…"
            sudo dnf install -y python3-psutil python3-gobject 2>/dev/null || {
                echo "   ERROR: No se pudieron instalar las dependencias."
                echo "   Ejecute manualmente: sudo dnf install python3-psutil python3-gobject"
                exit 1
            }
        }
    fi
else
    echo "   NOTA: No se detectó dnf. Asegúrese de tener instalado:"
    echo "         python3-psutil python3-gobject (GTK3)"
fi

# ── Directorios ───────────────────────────────────────────────────────────
echo "[2/4] Creando directorios…"
mkdir -p "$BIN_DIR" "$APP_DIR" "$AUTOSTART_DIR" "$ICON_DIR"

# ── Copiar archivos ──────────────────────────────────────────────────────
echo "[3/4] Instalando archivos…"
cp "$SCRIPT_DIR/monitor.py" "$APP_DIR/$APP_NAME.py"
chmod +x "$APP_DIR/$APP_NAME.py"

# Crear script de lanzamiento
cat > "$BIN_DIR/$APP_NAME" << LAUNCHER
#!/usr/bin/env bash
exec python3 "$APP_DIR/$APP_NAME.py" "\$@"
LAUNCHER
chmod +x "$BIN_DIR/$APP_NAME"

# ── Icono SVG inline ─────────────────────────────────────────────────────
cat > "$ICON_DIR/$APP_NAME.svg" << 'ICON'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
  <rect x="6" y="28" width="8" height="14" rx="2" fill="#42A5F5"/>
  <rect x="18" y="18" width="8" height="24" rx="2" fill="#66BB6A"/>
  <rect x="30" y="10" width="8" height="32" rx="2" fill="#FFA726"/>
  <circle cx="12" cy="18" r="3" fill="#1E88E5"/>
  <circle cx="24" cy="12" r="3" fill="#43A047"/>
  <circle cx="36" cy="6" r="3" fill="#F57C00"/>
</svg>
ICON

# Actualizar caché de iconos
gtk-update-icon-cache -f -t "$HOME/.local/share/icons" 2>/dev/null || true

# ── Desktop + autostart ──────────────────────────────────────────────────
echo "[4/4] Creando entrada de menú y autostart…"

DESKTOP_FILE="$HOME/.local/share/applications/$APP_NAME.desktop"
cat > "$DESKTOP_FILE" << DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=Monitor de Recursos
Comment=Widget flotante de CPU, RAM y red
Exec=$BIN_DIR/$APP_NAME
Icon=$APP_NAME
Terminal=false
Categories=System;Monitor;GTK;
StartupNotify=false
DESKTOP

# Autostart
cp "$DESKTOP_FILE" "$AUTOSTART_DIR/$APP_NAME.desktop"

# ── PATH check ──────────────────────────────────────────────────────────
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo ""
    echo "==> ATENCIÓN: $BIN_DIR no está en su PATH."
    echo "    Agregue esta línea a su ~/.bashrc o ~/.zshrc:"
    echo "    export PATH=\"\$PATH:$BIN_DIR\""
fi

echo ""
echo "==> Instalación completada."
echo "    Ejecute:  resource-monitor"
echo "    (o busque 'Monitor de Recursos' en el menú de aplicaciones)"
echo "    El programa se iniciará automáticamente al iniciar sesión."
