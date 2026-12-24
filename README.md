# VideoNevera
Una nevera para comunicarse.

Abre la puerta de la nevera y verás a la otra persona al fondo, detrás de la comida. Si no está, déjale un mensaje grabado.

**Pruébala:** https://skymaker.github.io/VideoNevera/

## Cómo funciona
- Toda la aplicación es un solo archivo, `index.html`. Para poder instalarla hacen falta además `manifest.webmanifest`, `sw.js` y la carpeta `iconos`, porque los navegadores los piden aparte.
- **Invitar** crea un enlace para una nevera de dos personas. Quien tenga el enlace puede entrar.
- La videollamada va directa de navegador a navegador por WebRTC. [Trystero](https://github.com/dmotz/trystero) usa relés públicos de Nostr solo para poner en contacto a los dos navegadores, con el saludo cifrado.
- Si una red bloquea la conexión directa, hace falta un servidor de retransmisión (TURN). La app no trae ninguno: sus datos se escriben en **Invitar** y viajan dentro del enlace, así que no están en este repositorio. Solo se usa cuando falla la vía directa, y el video pasa cifrado.
- Los mensajes grabados se guardan en el navegador y se mandan por correo desde la aplicación de correo de cada persona.

## Instalarla
Pulsa **Instalar** en la esquina de la página.
- **Chrome o Edge, en ordenador o Android:** el navegador pide confirmación y la añade a tus aplicaciones.
- **iPhone y iPad:** Compartir y «Añadir a pantalla de inicio».
- **Safari en Mac:** Archivo y «Añadir al Dock».

En iPhone, iPad y Safari la app instalada empieza sin tu nevera: pega el enlace en **Invitar**. Los enlaces que recibas también pueden abrirse en el navegador en lugar de en la app.

## Cambiar la aplicación
`index.html` se genera, no lo edites a mano. Cambia `fuente/plantilla.html` y ejecuta:

```sh
pip install pillow
python fuente/montar.py fuente/fotogramas index.html
```

El icono es `fuente/icono.svg`. Después de cambiarlo, monta otra vez `index.html` y exporta los tamaños:

```sh
pip install cairosvg
python fuente/iconos.py iconos
```

La escena 3D está en `fuente/nevera3d.py` (Blender como módulo: `pip install bpy`). Por ejemplo:

```sh
python fuente/nevera3d.py 40.png --ang 40 --w 1300 --spp 24 --fuente fuente/fredoka.ttf --mano fuente/caveat.ttf
```

`fuente/trystero.min.js` es Trystero 0.27.0 empaquetado con esbuild a partir de `trystero-entrada.js`.

## Licencias
El código está bajo la GPL v3 (`LICENSE`). Trystero y @noble usan la licencia MIT, y las letras Caveat y Fredoka, la SIL Open Font License.
