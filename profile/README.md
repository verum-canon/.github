<h1 align="center">Verum</h1>

<p align="center">
  <strong>Que una cifra de negocio no la improvise un modelo.</strong><br>
  Definiciones corporativas versionadas, aprobadas por personas y consultables por agentes de IA.
</p>

---

Verum guarda las definiciones de una empresa (métricas, fórmulas, reglas y conceptos) con su versión
y su aprobación, y deja que los agentes de IA las consulten.

Cuando un agente pregunta «¿cuánto fue la comisión de este mes?», Verum no adivina: lee los datos
reales, aplica la definición aprobada para esa fecha y responde con **la versión usada y un recibo
que se puede comprobar**.

```text
una persona propone  →  otra persona aprueba  →  la definición queda publicada, con su versión

un agente pregunta   →  Verum lee los datos   →  calcula  →  responde con versión y recibo
```

## Qué lo distingue

- **Gobernado.** Ningún cambio se publica sin la aprobación de alguien distinto de quien lo propuso,
  y todo queda en un historial.
- **Exacto.** Las fórmulas usan aritmética decimal y el redondeo se declara en la definición.
- **Con vigencias.** Cada fecha se calcula con la regla que estaba aprobada para ella; si una
  pregunta mezcla reglas, Verum pregunta en vez de elegir.
- **Con datos reales.** Cada variable se lee con una consulta aprobada, en solo lectura.
- **Con recibo.** Cada cálculo deja un comprobante: qué definición, qué versión, qué datos.
- **Hecho para agentes.** Un servidor [MCP](https://modelcontextprotocol.io) y un kit de conexión para
  que cualquier agente lo use.

## Las piezas

| Pieza | Qué es |
|---|---|
| `verum-platform` | Arranque del sistema completo con Docker, documentos del producto y pruebas de punta a punta |
| `verum-gateway` | El núcleo en Rust: reglas, cálculo, API y servidor MCP |
| `verum-agent-kit` | La skill, las conexiones para cada agente y las preguntas de prueba |
| `verum-web` | El cliente web de gobernanza: proponer, revisar y aprobar |
| `verum-sdk-python`, `verum-sdk-typescript` | Clientes ligeros para usar Verum desde código |
| `verum-benchmarks` | Retos externos para medir a Verum frente a otros |

## Estado

Verum está **en desarrollo** y todavía no está listo para datos reales ni para producción. Los
repositorios son privados por ahora; este perfil se irá completando cuando haya algo público.

<sub>English, in one line: versioned, human-approved business definitions that AI agents can query, with exact calculations and a verifiable receipt for every answer.</sub>
