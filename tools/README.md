# tools

`build_assets.py` genera los SVG del perfil (`profile/assets/header.svg`, `flow.svg` y `stack.svg`).
**No edites los SVG a mano**: cambia el script y vuelve a generarlos.

El texto se convierte a trazados con Geist (la tipografía de la marca), por eso las imágenes no dependen
de fuentes ni de recursos externos. Las animaciones son CSS dentro del SVG y se apagan con «reducir
movimiento».

## Regenerar (Docker, desde la raíz de este repositorio, en PowerShell)

    docker run --rm -v "${PWD}:/repo" -v "${PWD}/../verum-web/node_modules/geist/dist/fonts:/fonts:ro" -w /repo python:3.12-slim sh -c "pip install -q fonttools==4.55.3 uharfbuzz==0.43.0 && python tools/build_assets.py"

Necesita `verum-web` clonado al lado, con `npm install` hecho (de ahí salen las fuentes).

## Licencias

- **Geist:** SIL Open Font License; solo se usan sus contornos, convertidos a trazados.
- **`icons/`:** iconos de [simple-icons](https://simpleicons.org) (CC0). Los logos son marcas de sus
  dueños y aquí solo indican qué tecnologías usa Verum.
- Dolt no tiene logo en esa colección; el script dibuja un icono genérico de base de datos.
- Colores y marca: `verum-web/brand/README.md`.
