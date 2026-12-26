# 40 Mil Millones: ¿cuánto vale tu uso de IA?

[![40 Mil Millones: una torre de cubos de vidrio encendidos](guia/assets/banner-es.jpg)](https://inematds.github.io/40bilhoes/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Quieres saber si la IA que pagas cada mes está valiendo la pena. Este kit gratuito lee los registros de Claude Code y de Codex en tu computadora y responde tres preguntas: cuánto usaste, qué quedó terminado y cuánto costaría eso pagando por uso, en la API. También trae el caso abierto de INEMA: 40,7 mil millones de tokens en 30 días (un token es un pedazo de palabra), lo que salió de ello y los US$ 29.216 que costaría en la API. Es un valor equivalente, no lo que se gastó. En reales brasileños, serían cerca de R$ 166 mil; al mismo ritmo, un año daría US$ 351 mil, o R$ 1,99 millones (proyección, con el dólar del 24/12/2026).

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/40bilhoes/guia/es/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)** · De dónde salió cada número: **[METODO.md](METODO.md)** (en portugués)

## Pide a tu IA que lo haga contigo

Abre Claude Code o Codex en la computadora en la que trabajas con IA y pega:

```
Quiero medir cuánta IA uso en esta computadora, qué quedó terminado y cuánto costaría eso en la API. Usa el kit https://github.com/inematds/40bilhoes, respóndeme en español, con un lenguaje sencillo, y usa la opción --idioma es en los dos programas (medir.py y produzi.py).
1. Lee el README y dime en pocas líneas qué lee el kit y qué no envía. Espera mi sí antes de descargarlo.
2. Ejecuta las pruebas y después el medidor para los últimos 30 días. Muestra los tokens, el valor equivalente en la API y el cambio. Si el programa dice que no se puede comparar, usa el período que sugiera.
3. Pregúntame en qué carpeta están mis proyectos y ejecuta el contador de producción para el mismo período.
4. Reúne todo en una tabla: cuánto usé, qué salió, cuánto costaría en la API.
5. Pregúntame cuánto pago de suscripción, si suelo llegar al límite del plan y qué quedó terminado que el programa no ve. Solo entonces dime si el plan parece holgado, justo o demasiado grande.
El valor en la API es una comparación, no mi factura: no lo llames gasto ni ahorro. No muestres fragmentos de mis conversaciones y no inventes números.
```

## Cuánto cuesta

La guía y el kit son gratis. Medir no gasta IA y no genera cobros por uso: son dos programas que suman números en tu computadora. Necesitas tener ya Claude Code o Codex, que vienen con las suscripciones de Claude y de ChatGPT; consulta el precio en el sitio oficial. Pedirle a la IA que ejecute y explique gasta un poco del límite de tu plan.

## Qué incluye el kit

Este kit sirve para que descubras cuánta IA usas, qué quedó terminado y cuánto costaría eso en la API. Para ello, recibes:

| Pieza | Para qué sirve |
|---|---|
| Medidor de uso (`medir.py`) | suma los tokens de Claude Code y de Codex y muestra el valor en la API |
| Contador de producción (`produzi.py`) | cuenta proyectos y cambios guardados en el mismo período |
| Respuesta en tres idiomas (`textos.json`) | portugués, inglés y español, con la opción `--idioma` |
| Tabla de precios (`precos.json`) | precios oficiales, con la fecha y las dos fuentes |
| Nuestro caso en datos (`dados/caso.json`) | las sumas de INEMA por semana y por mes |
| [Método](METODO.md) (en portugués) | de dónde salió cada número y qué quedó fuera |
| [Playbook](PLAYBOOK.es.md) | cómo construir el medidor desde cero |
| 11 pruebas automáticas (`testes.py`) | verifican las sumas, los precios y los idiomas |

---

## Instalación técnica

Necesita Python 3.8 o más reciente, sin dependencias, y git para el contador de producción. Probado en Linux, con Python 3.12, el 26/12/2026.

```bash
git clone https://github.com/inematds/40bilhoes
cd 40bilhoes
python3 testes.py                        # 11 pruebas
python3 medir.py --idioma es  # últimos 30 días, comparados con los 30 anteriores
python3 medir.py --dias 14 --idioma es   # otro período, respuesta en español
python3 produzi.py ~/projetos --idioma es            # commits y proyectos nuevos de una carpeta tuya
python3 produzi.py ~/projetos --idioma es --autor me@example.com --autor other@example.com
```

La opción `--json` devuelve los mismos números para otro programa.

### Qué lee

| Programa | Dónde están los registros | Qué se usa |
|---|---|---|
| Claude Code | `~/.claude*/projects/**/*.jsonl` | fecha, modelo y conteo de tokens |
| Codex | `~/.codex*/sessions/**/*.jsonl` | fecha, modelo y total acumulado |

Los textos de las conversaciones están en esos mismos archivos. El programa lee la línea, extrae los números y no muestra ni guarda el resto. Nada se envía a internet.

### Límites

- **Registro borrado.** Claude Code borra las conversaciones de más de 30 días (`cleanupPeriodDays`, en `~/.claude/settings.json`). Si el período anterior no está completo, `medir.py` no muestra el cambio y sugiere un período más corto. Para conservar 90 días: `"cleanupPeriodDays": 90`. Vale de ahí en adelante.
- **Sesión sin registro.** Una rutina automática que no guarda la conversación no aparece. En nuestro caso, `medir.py` muestra 31,7 mil millones, y la telemetría (el medidor que viene dentro de Claude Code), 40,7.
- **Precio.** Codex al precio Standard de solicitud corta: es un mínimo. En Claude, la cuenta deja fuera el modo rápido, el descuento por lotes y el recargo por región. Un modelo que no esté en `precos.json` queda fuera del valor y aparece en la respuesta.
- **Commits.** `produzi.py` cuenta los del correo configurado en git; para otros, `--autor`. El caso de INEMA también excluye los commits que solo pasan el trabajo de una sesión a otra.

## El proceso, de principio a fin

🧠 persona · ⚙️ script · 🤖 IA

1. ⚙️ `python3 testes.py`: verifica el kit.
2. ⚙️ `python3 medir.py --idioma es`: tokens, valor en la API y cambio.
3. ⚙️ `python3 produzi.py <carpeta> --idioma es`: lo que se guardó en el mismo período.
4. 🧠 Completar con lo que no se convierte en commit y con el precio de la suscripción.
5. 🤖 Reunir todo en una tabla y decir si el plan está holgado, justo o demasiado grande.
6. 🧠 Modelo nuevo o precio nuevo: comprobar en la página oficial, cambiar `precos.json` y la fecha `conferido_em`.

Licencia [MIT](LICENSE). Hecho en [INEMA.CLUB](https://inema.club).
