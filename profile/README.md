<p align="center">
  <img src="assets/header.svg" alt="verum: que una cifra de negocio no la improvise un modelo" width="100%">
</p>

Verum guarda las definiciones de una empresa (métricas, fórmulas, reglas y conceptos) con su versión
y su aprobación, y deja que los agentes de IA las consulten.

Cuando un agente pregunta «¿cuánto fue la comisión de este mes?», Verum no adivina: lee los datos
reales, aplica la definición aprobada para esa fecha y responde con **la versión usada y un recibo
que se puede comprobar**.

## Cómo funciona

<p align="center">
  <img src="assets/flow.svg" alt="Gobernar: una persona propone, otra persona aprueba y se publica una versión nueva. Consultar: el agente pregunta, Verum lee los datos reales, calcula con decimales exactos y responde con la versión y un recibo." width="100%">
</p>

## Qué lo distingue

<table>
  <tr>
    <td width="50%"><b>Gobernado</b><br>Nada se publica sin la aprobación de alguien distinto de quien lo propuso, y todo queda en un historial.</td>
    <td width="50%"><b>Exacto</b><br>Las fórmulas usan aritmética decimal y el redondeo se declara en la definición.</td>
  </tr>
  <tr>
    <td><b>Con vigencias</b><br>Cada fecha se calcula con la regla que estaba aprobada para ella; si una pregunta mezcla reglas, Verum pregunta en vez de elegir.</td>
    <td><b>Con datos reales</b><br>Cada variable se lee con una consulta aprobada, en solo lectura.</td>
  </tr>
  <tr>
    <td><b>Con recibo</b><br>Cada cálculo deja un comprobante: qué definición, qué versión, qué datos.</td>
    <td><b>Hecho para agentes</b><br>Un servidor <a href="https://modelcontextprotocol.io">MCP</a> y un kit de conexión para que cualquier agente lo use.</td>
  </tr>
</table>

## El stack

<p align="center">
  <img src="assets/stack.svg" alt="Tecnologías de Verum por capa. Núcleo: Rust y MCP. Datos: Dolt, PostgreSQL y Supabase. Web: Next.js, React, TypeScript y Vercel. Agentes: Claude y Gemini. Herramientas: Docker, Python y GitHub Actions." width="100%">
</p>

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
