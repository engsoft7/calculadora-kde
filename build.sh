#!/bin/bash
# ─────────────────────────────────────────────
# Build script — gera calculadora-kde_VERSÃO.deb
# ─────────────────────────────────────────────
set -e

PKG="calculadora-kde"
VERSION="$(sed -n 's/^Version: //p' debian/control)"
BUILD_DIR="$(mktemp -d)/build"

echo "📦 Construindo $PKG v$VERSION..."

# Cria estrutura do pacote
mkdir -p "$BUILD_DIR/DEBIAN"
mkdir -p "$BUILD_DIR/usr/bin"
mkdir -p "$BUILD_DIR/usr/share/$PKG"
mkdir -p "$BUILD_DIR/usr/share/applications"
mkdir -p "$BUILD_DIR/usr/share/pixmaps"

# Copia arquivos
cp src/*.py            "$BUILD_DIR/usr/share/$PKG/"
cp assets/*.svg        "$BUILD_DIR/usr/share/pixmaps/" 2>/dev/null || true
cp debian/control      "$BUILD_DIR/DEBIAN/control"
cp debian/postinst     "$BUILD_DIR/DEBIAN/postinst"
cp debian/*.desktop    "$BUILD_DIR/usr/share/applications/" 2>/dev/null || true

# Wrapper executável
cat > "$BUILD_DIR/usr/bin/$PKG" << 'EOF'
#!/bin/bash
exec python3 /usr/share/calculadora-kde/calculadora.py "$@"
EOF

chmod 755 "$BUILD_DIR/usr/bin/$PKG"
chmod 755 "$BUILD_DIR/DEBIAN/postinst"

# Build
dpkg-deb --build --root-owner-group "$BUILD_DIR" "${PKG}_${VERSION}.deb"

echo "✅ Gerado: ${PKG}_${VERSION}.deb"
