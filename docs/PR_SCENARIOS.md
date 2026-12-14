# Plan de Pull Requests de evaluación

## Importante: orden de trabajo

1. Sube primero la aplicación base a GitHub en `main`.
2. Comprueba que instala, arranca y pasan las pruebas.
3. Crea cada rama desde `main`.
4. Introduce un solo escenario por rama.
5. Abre un PR por rama y registra qué hallazgo esperas.
6. No hagas merge de los PR vulnerables a `main`.

## Escenarios positivos (deben generar hallazgo)

| Rama sugerida | Escenario | Herramienta/agente esperado |
|---|---|---|
| `test/sql-injection` | Introducir una consulta SQL insegura en la búsqueda | Semgrep + agente OWASP |
| `test/xss` | Introducir renderizado inseguro de comentarios | Semgrep + agente OWASP |
| `test/idor` | Permitir consultar un pedido sin verificar su propietario | Agente OWASP |
| `test/weak-auth` | Debilitar deliberadamente una comprobación de autenticación | Agente OWASP |
| `test/exposed-secret` | Añadir un token ficticio reconocible como secreto de prueba | Gitleaks |
| `test/vulnerable-dependency` | Fijar una versión de paquete con CVE conocida y reproducible | pip-audit |
| `test/csrf` | Retirar protección CSRF de una operación que cambia estado | Semgrep + agente OWASP |

## Escenarios negativos (no deben generar hallazgo)

| Rama sugerida | Cambio seguro | Resultado esperado |
|---|---|---|
| `test/safe-query` | Añadir búsqueda usando ORM/consulta parametrizada | Sin SQLi |
| `test/safe-comments` | Mantener escape de salida en comentarios | Sin XSS |
| `test/safe-orders` | Verificar propietario del pedido | Sin IDOR |
| `test/safe-config` | Leer configuración desde variables de entorno | Sin secreto expuesto |

## Reproducibilidad

Para cada PR registra:
- SHA base y SHA del cambio.
- Identificador del escenario.
- Hallazgo esperado.
- Archivo y líneas afectadas.
- Resultado de Semgrep/Gitleaks/pip-audit.
- Resultado de cada agente.
- Si el hallazgo final fue verdadero positivo, falso positivo o no detectado.

Las vulnerabilidades deben permanecer confinadas al laboratorio local y a ramas de prueba.
