# Arquitectura propuesta: cerebro por capas con memoria en Obsidian

Estado a 14 de diciembre de 2026. Es una **propuesta**. La enseña `visor3d/cerebro.html`
(se abre con el botón «Cerebro» del visor) y este documento la resume. Cada capa lleva
una etiqueta de estado: *En el prototipo*, *En parte* o *Propuesta*. Al cambiar el
prototipo, hay que actualizar las etiquetas en `cerebro.html` y aquí.

## Capas

| Capa | Estado | Qué hace | Hoy |
| --- | --- | --- | --- |
| Cerebro | Propuesta | Recibe cada turno, decide qué agentes intervienen, une sus respuestas en una y consulta la memoria. Orquestador, memoria de trabajo y bóveda de Obsidian. | No existe en el repositorio. |
| Agentes | En parte | Especialistas: guía, conocimiento, idiomas, gestos, seguridad y memoria. | Un coreógrafo (Gemini Robotics ER 2) decide gesto, punto y palabra. |
| Diálogo | En el prototipo | Entiende intención e idioma y mantiene el hilo. | Guía conversacional que ve la obra y responde en varios idiomas. |
| Percepción | En el prototipo | Cámara, micrófonos y voz a texto. | Cámara, micrófono y transcripción local con Whisper. |
| Expresión | En el prototipo | Voz, cara con subtítulos, gestos y puntero, sincronizados palabra a palabra. | Voz con marcas de palabra y gestos anclados al audio. |
| Control y seguridad | En el prototipo | Cinemática inversa, límites y parada segura, usando solo lo que miden los sensores. | Control sensorial probado en simulación; los brazos reales siguen pendientes de prueba y calibración. |

## Agentes

El **orquestador** escucha cada turno, reparte el trabajo, comprueba que las
respuestas encajan y devuelve una sola: qué decir, qué enseñar en la pantalla y qué
gesto hacer.

| Agente | Función | Consulta | Entrega |
| --- | --- | --- | --- |
| Guía | «Dónde está» y «cómo llego». | Lugares | Respuesta y punto que señalar. |
| Conocimiento | Explica obras, exposiciones, estudios o servicios. | Contenido, preguntas frecuentes | Explicación breve, con la nota de la que sale. |
| Idiomas | Detecta el idioma y adapta respuesta y tono. | Idiomas (glosario) | Texto en el idioma de quien pregunta. |
| Gestos | Convierte la respuesta en movimiento. | Posiciones de cada lugar | Coreografía que valida la capa de control. |
| Seguridad | Revisa gestos y frases antes de que salgan; puede frenarlos. | Normas | Visto bueno o veto. |
| Memoria | Resume la sesión y propone notas nuevas para revisión humana. | Bandeja de entrada (lee y escribe) | Temas frecuentes, sin datos personales. |

## Memoria: bóveda de Obsidian

Todo lo que el robot sabe vive en una bóveda de notas Markdown enlazadas. Es la
memoria a largo plazo y el sitio donde el personal actualiza contenidos sin programar.

- Archivos Markdown abiertos, legibles por personas y agentes.
- Los enlaces `[[entre notas]]` forman un grafo (del lugar a lo que hay cerca).
- Las propiedades de cada nota (tipo, idiomas, punto que señalar) son datos que los
  agentes usan directamente.
- Funciona sin conexión y se versiona con Git.
- Los agentes buscan por enlaces, propiedades y texto, y responden citando la nota. Si
  algo no está, el robot lo dice en vez de inventarlo.
- El agente de memoria deja propuestas en «Bandeja de entrada»; solo pasan a la
  bóveda cuando una persona las aprueba.

Ejemplo de nota (de `cerebro.html`, datos de ejemplo):

```markdown
---
tipo: lugar
edificio: ESI · hall
señalar: [-12, 1.2, 0]
idiomas: [es, en]
horario: por completar
relacionado: [[Salida]], [[Planos de plantas]]
---
# Secretaría
Al fondo del pasillo que sale de la entrada.
Ver también [[Planos de plantas]].
```

## Ejemplo: «¿Dónde está la secretaría?»

1. **Percepción**: la cámara ve que alguien se acerca y mira al robot; el micrófono
   recoge la pregunta y la pasa a texto.
2. **Diálogo**: intención orientación, idioma español, lugar secretaría.
3. **Cerebro**: el orquestador llama al agente guía, que abre la nota `[[Secretaría]]`.
4. **Agentes**: guía redacta la respuesta; gestos decide señalar con el brazo derecho al
   decir «secretaría»; seguridad da el visto bueno.
5. **Expresión**: el robot lo dice, enseña la foto del sitio con subtítulos y señala.
6. **Control**: la cinemática inversa lleva el brazo dentro de sus límites; si alguien se
   acerca demasiado, se detiene.
7. **Memoria**: se anota el tema, «secretaría», sin ningún dato de la persona.

El visor reproduce este caso en el hall de la ESI (botón «Verlo en el visor»).

## Principios

- **Seguridad primero**: la capa de control tiene la última palabra. El cerebro pide
  gestos y nunca mueve los motores directamente.
- **Control solo con sensores**: igual en simulación que en el robot real.
- **Respuestas con fuente**: cada respuesta sale de una nota de la bóveda.
- **Privacidad**: no se guardan caras ni voces; la memoria recoge temas, nunca datos
  personales.
- **Las personas mandan en el contenido**: el personal edita la bóveda; lo que propone
  el robot pasa por revisión.
- **Modular**: cada agente se mejora o sustituye sin tocar los demás.
- **Si falla la red**: reflejos y seguridad funcionan en el propio robot; sin conexión
  pasa a un modo básico con respuestas preparadas.

## Encaje con la regla sensorial (`AGENTS.md`)

Esta arquitectura no cambia la regla de control exclusivamente sensorial. Al
implementarla:

- Un agente puede decidir *qué* gesto o destino pedir usando la bóveda, que cuenta como
  memoria y consignas externas. La ejecución sigue en la capa de control, que decide
  solo con mediciones del robot, estimaciones causales, calibración, consignas externas,
  acciones emitidas y memoria.
- Las coordenadas de `señalar` de la bóveda son consignas nominales. No deben salir de
  la geometría ni del estado interno de MuJoCo ni del visor 3D.
- Antes de certificar un agente que cambie una acción desplegada, rastrear sus entradas
  y comprobar la invariancia: con sensores, consignas y memoria iguales, cambiar la
  verdad privilegiada no debe cambiar la acción.

## Pendiente

- Orquestador y bóveda: no existen en el código; solo están en la propuesta.
- Agentes guía, conocimiento, idiomas, seguridad y memoria como componentes separados.
- Flujo de revisión humana de la «Bandeja de entrada».
- Modo básico sin red con respuestas preparadas.
- Probar la capa de control con los brazos reales (pendiente de calibración).
