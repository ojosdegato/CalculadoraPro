#!/usr/bin/env bash

set -euo pipefail

# ==========================================
# CALCULADORA TUXIGMA
# Construccion del paquete Debian
# ==========================================

PACKAGE="calculadora-tuxigma"
VERSION="0.1.0-1"
ARCH="all"

AUTHOR="Javier Cachón Garrido"
EMAIL="contacto@javiercachon.es"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

BUILD_DIR="$HOME/paquetes-tuxigma/build-debian"

OUTPUT_DIR="$HOME/paquetes-tuxigma"

OUTPUT="$OUTPUT_DIR/${PACKAGE}_${VERSION}_${ARCH}.deb"

echo "========================================"
echo " CALCULADORA TUXIGMA"
echo " Construccion Debian"
echo "========================================"

# Comprobar dependencias

for cmd in dpkg-deb python3 gzip; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "ERROR: Falta $cmd"
        exit 1
    fi
done

# Comprobar archivos del proyecto

for path in app core ui LICENSE; do
    if [ ! -e "$PROJECT_DIR/$path" ]; then
        echo "ERROR: Falta $path"
        exit 1
    fi
done

# Crear estructura limpia

mkdir -p "$OUTPUT_DIR"

rm -rf "$BUILD_DIR"

mkdir -p "$BUILD_DIR/DEBIAN"

mkdir -p "$BUILD_DIR/usr/lib/$PACKAGE"

mkdir -p "$BUILD_DIR/usr/bin"

mkdir -p "$BUILD_DIR/usr/share/applications"

mkdir -p "$BUILD_DIR/usr/share/pixmaps"

mkdir -p "$BUILD_DIR/usr/share/doc/$PACKAGE"

mkdir -p "$BUILD_DIR/usr/share/man/man1"

# Copiar codigo fuente

cp -a "$PROJECT_DIR/app" \
      "$PROJECT_DIR/core" \
      "$PROJECT_DIR/ui" \
      "$BUILD_DIR/usr/lib/$PACKAGE/"

# Eliminar archivos temporales

find "$BUILD_DIR/usr/lib/$PACKAGE" \
    -type d -name "__pycache__" \
    -prune -exec rm -rf {} +

find "$BUILD_DIR/usr/lib/$PACKAGE" \
    -type f -name "*.pyc" -delete

# Crear lanzador

cat > "$BUILD_DIR/usr/bin/$PACKAGE" <<'EOF'
#!/bin/sh

APP_DIR="/usr/lib/calculadora-tuxigma"

export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"

exec /usr/bin/python3 -c \
    "from app.application import run; run()" "$@"
EOF

chmod 755 "$BUILD_DIR/usr/bin/$PACKAGE"

# Instalar icono

install -m 644 \
    "$PROJECT_DIR/app/assets/calculadora-tuxigma.png" \
    "$BUILD_DIR/usr/share/pixmaps/calculadora-tuxigma.png"

# Crear acceso al menu

cat > "$BUILD_DIR/usr/share/applications/$PACKAGE.desktop" <<'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Calculadora Tuxigma
Comment=Calculadora cientifica y para programadores
Exec=calculadora-tuxigma
Icon=calculadora-tuxigma
Terminal=false
Categories=Utility;Calculator;
StartupNotify=true
EOF

# Crear metadatos Debian

cat > "$BUILD_DIR/DEBIAN/control" <<EOF
Package: $PACKAGE
Version: $VERSION
Section: math
Priority: optional
Architecture: $ARCH
Maintainer: $AUTHOR <$EMAIL>
Depends: python3 (>= 3.14), python3-pyside6.qtcore (>= 6.8), python3-pyside6.qtgui (>= 6.8), python3-pyside6.qtwidgets (>= 6.8), python3-pyside6.qtnetwork (>= 6.8)
Homepage: https://javiercachon.com
Description: Calculadora cientifica y de programacion para Linux
 Aplicacion grafica desarrollada en Python y Qt6.
 Incluye operaciones matematicas, herramientas cientificas,
 funciones para programadores y conversiones de unidades.
EOF

# Incorporar licencia

cp "$PROJECT_DIR/LICENSE" \
    "$BUILD_DIR/usr/share/doc/$PACKAGE/LICENSE"

cat > "$BUILD_DIR/usr/share/doc/$PACKAGE/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Calculadora Tuxigma
Upstream-Contact: $AUTHOR <$EMAIL>
Source: https://javiercachon.com

Files: *
Copyright: 2026 $AUTHOR
License: GPL-3+
 El texto de la licencia GPL version 3 se encuentra en
 /usr/share/common-licenses/GPL-3.
EOF

# Crear historial Debian

cat > "$BUILD_DIR/usr/share/doc/$PACKAGE/changelog.Debian" <<EOF
$PACKAGE ($VERSION) unstable; urgency=medium

  * Primera version empaquetada para Debian y Ubuntu.
  * Interfaz grafica Qt6 mediante PySide6.
  * Dependencias Qt6 proporcionadas por el sistema.
  * Correcciones de estructura y metadatos Debian.

 -- $AUTHOR <$EMAIL>  $(date -R)
EOF

gzip -n -9 \
    "$BUILD_DIR/usr/share/doc/$PACKAGE/changelog.Debian"

# Crear pagina de manual

cat > "$BUILD_DIR/usr/share/man/man1/$PACKAGE.1" <<EOF
.TH CALCULADORA-TUXIGMA 1 "2026" "0.1.0" "Manual de usuario"
.SH NAME
calculadora-tuxigma \- calculadora grafica para Linux
.SH SYNOPSIS
.B calculadora-tuxigma
.SH DESCRIPTION
Calculadora grafica desarrollada en Python 3.14 y Qt6.
.SH AUTHOR
Javier Cachon Garrido.
.SH LICENSE
GPL-3.0-or-later.
EOF

gzip -n -9 "$BUILD_DIR/usr/share/man/man1/$PACKAGE.1"

# Construir paquete

dpkg-deb \
    --root-owner-group \
    --build "$BUILD_DIR" \
    "$OUTPUT"

# Verificar metadatos

dpkg-deb --info "$OUTPUT"

echo ""
echo "========================================"
echo " PAQUETE GENERADO"
echo "========================================"
echo "$OUTPUT"
