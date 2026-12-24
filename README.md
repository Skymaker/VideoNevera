# VideoNevera
Una nevera para comunicarse.

Abre la puerta de la nevera y verás a la otra persona al fondo, detrás de la comida. Si no está, déjale un mensaje grabado.

**Pruébala:** https://skymaker.github.io/VideoNevera/

## Cómo funciona
- Toda la aplicación es un solo archivo, `index.html`. Para poder instalarla hacen falta además `manifest.webmanifest`, `sw.js` y la carpeta `iconos`, porque los navegadores los piden aparte.
- Solo funciona en ordenador. En móviles y tabletas aparece un aviso en lugar de la nevera.
- **Invitar** crea un enlace para una nevera de dos personas. Quien tenga el enlace puede entrar.
- La videollamada va directa de navegador a navegador por WebRTC. [Trystero](https://github.com/dmotz/trystero) usa relés públicos de Nostr solo para poner en contacto a los dos navegadores, con el saludo cifrado.
- La conexión es siempre directa. Si una de las dos redes la bloquea, la llamada no conecta y la app lo avisa.
- Los mensajes se graban dentro de la nevera: el propio archivo de video empieza con la puerta abriéndose y acaba con la puerta cerrándose. Es vertical, de proporción 3:4.
- Los mensajes grabados se guardan en el navegador hasta que los borras. Se pueden descargar al ordenador o compartir con el menú del sistema, si el navegador sabe compartir archivos.

## Instalarla
Pulsa **Instalar** en la esquina de la página.
- **Chrome o Edge:** el navegador pide confirmación y la añade a tus aplicaciones.
- **Safari en Mac:** Archivo y «Añadir al Dock».

En Safari la app instalada empieza sin tu nevera: pega el enlace en **Invitar**. Los enlaces que recibas también pueden abrirse en el navegador en lugar de en la app.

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

Los mensajes grabados no llevan la nota de la puerta. Sus trozos de puerta limpia están en `fuente/fotogramas/sin-nota` y salen del mismo comando con `--sin-nota`.

`fuente/trystero.min.js` es Trystero 0.27.0 empaquetado con esbuild a partir de `trystero-entrada.js`. `fuente/mp4-muxer.min.js` es mp4-muxer 5.2.2, empaquetado igual (`--global-name=Mp4 --format=iife`) a partir de `mp4-muxer-entrada.js`: escribe el archivo de los mensajes, con más calidad mientras se mueve la puerta. Los navegadores sin WebCodecs usan su propio grabador, con menos calidad.

## Licencias
El código está bajo la GPL v3 (`LICENSE`). Trystero, @noble y mp4-muxer usan la licencia MIT, y las letras Caveat y Fredoka, la SIL Open Font License.
