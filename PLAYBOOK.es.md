# Playbook: de la carpeta vacía al medidor de uso de IA

Para quien quiere construir su propia versión o añadir otra IA. Quien solo quiere medir usa la [guía](https://inematds.github.io/40bilhoes/guia/es/).

## El diseño

```mermaid
flowchart LR
  A[registros de Claude Code] --> M[medir.py]
  B[registros de Codex] --> M
  P[precos.json] --> M
  T[textos.json] --> M
  G[historial de git] --> R[produzi.py]
  T --> R
  M --> V[tokens, valor en la API, cambio]
  R --> W[proyectos y commits]
  V --> D[tú decides]
  W --> D
```

## La carpeta

```
40bilhoes/
  medir.py        lee los registros, suma y aplica el precio
  produzi.py      cuenta commits y proyectos nuevos
  precos.json     precio por millón de tokens, fecha y fuentes
  textos.json     las frases de la respuesta, en tres idiomas
  testes.py       11 pruebas con registros inventados
  dados/          caso.json, solo con sumas
  METODO.md       de dónde salió cada número (en portugués)
  guia/           la página, con en/ y es/
```

## Etapa 1: la tabla de precios

```
Crea precos.json con el precio por millón de tokens de cada modelo que uso, leído ahora en las páginas oficiales de Anthropic y de OpenAI. Separa entrada, escritura de caché de 5 minutos y de 1 hora, lectura de caché y salida. Guarda la fecha y las direcciones. El modelo que cobra más en una petición larga tiene los dos precios y el tamaño en el que cambia.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: abres la página oficial y encuentras los mismos números.

## Etapa 2: sumar Claude Code

```
Crea medir.py, en Python sin dependencias. Lee ~/.claude*/projects/**/*.jsonl. Cada respuesta aparece en varias líneas con el mismo id: vale la última. Suma entrada, escritura de caché, lectura de caché y salida, con la fecha en la zona horaria de la computadora. Dos cuentas pueden compartir la misma carpeta mediante un enlace: cuéntala una sola vez. No muestres ningún texto de las conversaciones.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: una respuesta repetida en dos líneas se cuenta una sola vez.

## Etapa 3: sumar Codex

```
Añade ~/.codex*/sessions/**/*.jsonl. Codex guarda el total acumulado de la sesión, no el de cada respuesta: suma las diferencias e ignora las líneas iguales a la anterior. El modelo está en la línea turn_context.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: los totales de 1, 1 y 3 millones suman 3 millones, no 5.

## Etapa 4: el valor en la API y la respuesta

```
Multiplica cada tipo de token por su precio en precos.json y suma en US$. Quita la fecha del final del nombre del modelo antes de buscar el precio. Si la respuesta de Claude incluyó un consejero (iterations con type advisor_message: otro modelo que opina a mitad de camino), cobra su parte al precio de su propio modelo. En Codex, la entrada ya incluye lo que vino de la caché: resta esa parte de la entrada antes de cobrar. Solo para un modelo que tiene dos precios en precos.json (hoy, Haiku 5.5): por encima del tamaño guardado, usa el precio de solicitud larga. En Codex, usa siempre el precio Standard de solicitud corta y anota en el README que ese valor es un mínimo. Un modelo sin precio queda fuera del valor y aparece en la respuesta con su nombre. Pon todas las frases en textos.json, en portugués, inglés y español, con la opción --idioma, y escribe los números y los dólares a la manera de cada idioma. Di siempre que es el valor equivalente en la API, no la factura.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: 1 millón de tokens de salida de un modelo de US$ 20 da US$ 20, en los tres idiomas. En Codex, 3 millones de entrada con 1 millón proveniente de la caché cobran 2 millones al precio completo y 1 millón al precio de caché.

## Etapa 5: comparar sin engañar

```
Compara los últimos N días completos con los N anteriores. Si alguno de los programas no tiene registros desde el comienzo del periodo anterior, no muestres el cambio: di desde cuándo hay registros y sugiere el periodo más largo que se puede comparar.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: con registros solo de los últimos 28 días, la respuesta sugiere 14 y no muestra ningún porcentaje.

## Etapa 6: contar lo que se produjo

```
Crea produzi.py. Dada una carpeta, busca los proyectos con git y cuenta, en los mismos dos periodos, mis commits sin merge, los proyectos modificados y los proyectos nuevos. El mismo commit en dos copias se cuenta una sola vez. Un proyecto que cloné de otra persona no es un proyecto nuevo mío. Solo lee, no cambies nada.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: un proyecto clonado aparece como modificado, pero no como nuevo.

## Etapa 7: probar

```
Escribe testes.py con registros inventados en una carpeta temporal: respuesta repetida, cuenta compartida, el día de hoy excluido, modelo sin precio, línea dañada, registro borrado y los tres idiomas.
Respóndeme en español y usa --idioma es en los dos programas, medir.py y produzi.py.
```

Listo cuando: `python3 testes.py` termina en `OK`.

## Añadir otra IA

Tiene que guardar en la computadora la fecha, el modelo y los tokens de cada respuesta. Escribe una función que lea un archivo y devuelva, para cada respuesta, una línea `(dia, serviço, modelo, tokens, valor)`, es decir, día, servicio, modelo, tokens y valor. Después conecta la carpeta en `arquivos()` y pon el precio en `precos.json`.

## Ejecutarlo cada mes

En Linux o en Mac, una línea en `crontab -e` guarda el resultado el día 1 de cada mes, a las 8 h (cambia la ruta):

```
0 8 1 * * cd ~/40bilhoes && python3 medir.py --idioma es >> ~/meu-uso-de-ia.txt
```

## Quién hace qué

| Paso | Quién |
|---|---|
| Leer los precios oficiales y poner la fecha | tu IA, y tú lo compruebas |
| Sumar y comparar | `medir.py` y `produzi.py` |
| Decir qué quedó realmente terminado | tú |
| Decidir sobre el plan | tú |
