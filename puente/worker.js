// Reparte claves temporales del servidor de retransmisión (TURN) de Cloudflare a quien presente el código.
// Secretos, nunca en el repositorio: TURN_ID, TURN_SECRETO y CODIGO. Variable: ORIGEN, la web que puede usarlo.
const HORAS = 24;

const huella = async t => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)));
async function iguales(a, b) {                  // tarda lo mismo acierte o no
  const [x, y] = await Promise.all([huella(a), huella(b)]);
  return x.reduce((d, v, i) => d | v ^ y[i], 0) === 0;
}

export default {
  async fetch(req, env) {
    const cabeceras = { 'Access-Control-Allow-Origin': env.ORIGEN, 'Access-Control-Allow-Headers': 'Authorization', 'Access-Control-Max-Age': '86400', 'Cache-Control': 'no-store', Vary: 'Origin' };
    const decir = (estado, cuerpo) => Response.json(cuerpo, { status: estado, headers: cabeceras });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cabeceras });
    if (req.method !== 'GET') return decir(405, { error: 'metodo' });
    if (!env.CODIGO || !env.TURN_ID || !env.TURN_SECRETO) return decir(500, { error: 'configuracion' });
    const codigo = /^Bearer (.{1,200})$/.exec(req.headers.get('Authorization') || '')?.[1] || '';
    if (!await iguales(codigo, env.CODIGO)) return decir(401, { error: 'codigo' });
    try {
      const r = await fetch(`https://rtc.live.cloudflare.com/v1/turn/keys/${env.TURN_ID}/credentials/generate-ice-servers`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${env.TURN_SECRETO}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ ttl: HORAS * 3600 })
      });
      if (!r.ok) return decir(502, { error: 'cloudflare' });
      return decir(200, { iceServers: (await r.json()).iceServers });
    } catch { return decir(502, { error: 'cloudflare' }); }
  }
};
