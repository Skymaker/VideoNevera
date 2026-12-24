# Puente de claves
Función de Cloudflare Workers que da a VideoNevera claves de 24 horas para el servidor de retransmisión (TURN) de Cloudflare.

1. En el panel de Cloudflare, **Realtime > TURN Server**, crea una clave y guarda su identificador y su secreto.
2. Desde esta carpeta, publica la función con `npx wrangler deploy`.
3. Guarda los secretos con `npx wrangler secret put TURN_ID`, `TURN_SECRETO` y `CODIGO`. El código lo inventas tú: largo y al azar.
4. En la app, **Invitar > ¿La llamada no conecta entre redes distintas?**, escribe la dirección de la función y el código.

El código viaja dentro del enlace de invitación. Para dejar fuera a quien lo tenga, cambia `CODIGO`.
