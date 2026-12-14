# Casos de uso del robot guía

Estado a 14 de diciembre de 2026. Resume `visor3d/casos-de-uso.json` (catálogo de
ideas) y los cuatro casos con demostración en el visor. Son ideas y demostraciones,
no despliegues validados.

## Casos con demostración en el visor

| Caso | Escenario | Pantalla del robot | Puntero | Datos |
| --- | --- | --- | --- | --- |
| Museo | Estudio | Cara con subtítulos | LED amarillo | Sin datos propios |
| Astronomía | Cielo nocturno | Cielo | Láser verde | `SKY_OBJ` en `index.html` (estrellas con AR/Dec J2000 aproximadas, noche de invierno a 46° N) |
| Universidad | Hall de la ESI en 360° y campus | Mapa, fotos del sitio y recorrido | LED amarillo | `universidad.json` (22 temas, 13 edificios) |
| Aeropuerto | Terminal ilustrada | Plano, ruta y recorrido por pasillos | Ámbar | Bloque `AIR` de `index.html` (inventado) |

- **Universidad**: el robot saluda, gira la vista por secretaría, exposición, planos y
  salida, responde por la biblioteca con el mapa y enseña el camino a las aulas con un
  recorrido de fotos reales. Cada tema apunta a un sitio del hall (`sala`) o a un edificio
  del campus (`lugar`).
- **Aeropuerto**: demo de unos 59 s. Señala facturación y seguridad, las puertas de
  embarque con plano y recorrido de tres pasillos, y las cintas de equipajes. Los
  pasillos son ilustraciones, no fotos.
- Los datos de ejemplo de Universidad y Aeropuerto son inventados y hay que sustituirlos
  por los reales antes de usarlos con público.

## Catálogo de ideas

13 sectores y 55 ideas. Para añadir más basta con editar el JSON (`sectores[]` →
`casos[]` con `titulo`, `texto` y un `demo` opcional: `museum`, `astro`, `uni`, `hall`
o `air`).

| Sector | Ideas | Con demo |
| --- | --- | --- |
| Cultura y patrimonio | 6 | Museo |
| Ciencia y divulgación | 4 | Astronomía |
| Educación | 6 | Universidad (hall y campus) |
| Transporte y movilidad | 4 | Aeropuerto |
| Turismo y hostelería | 5 | |
| Comercio | 4 | |
| Eventos y congresos | 4 | |
| Servicios públicos y salud | 4 | |
| Empresas e industria | 3 | |
| Accesibilidad e inclusión | 6 | |
| Seguridad y emergencias | 3 | |
| Investigación y desarrollo | 3 | |
| Ocio y comunidad | 3 | |

Notas de alcance que ya recoge el catálogo:

- Hospitales y centros de salud: solo orientación, nunca información médica.
- Evacuación: siempre como apoyo a la señalización oficial.
- Lengua de signos: idea a estudiar; haría falta manos de cinco dedos, como en el
  concepto futuro, que es solo un diseño.
- Personas ciegas o con baja visión: describir el camino con palabras y referencias,
  no solo señalando.
- Mejorar la señalización: las preguntas más repetidas, sin datos personales, indicarían
  qué carteles faltan.
- Control de brazos con sensores: banco de pruebas del SO-101 a partir de sus sensores,
  primero en simulación y después en real, de acuerdo con `AGENTS.md`.

## Diagramas UML

`visor3d/casos-de-uso-uml.html` tiene un diagrama por caso (Universidad, Museo,
Astronomía y Aeropuerto) con actores, relaciones `include`/`extend`, herencia y la
especificación de cada caso de uso (flujo, pre y postcondición, condiciones de las
extensiones). Los casos marcados a trazos con «aún no está en el visor» son
**propuestas**. Se abre desde «Casos de uso» → «Diagrama UML» y cada diagrama se puede
descargar en SVG.

## Relación con el resto del proyecto

Los casos de uso se apoyan en la arquitectura descrita en
[ARQUITECTURA_CEREBRO.md](ARQUITECTURA_CEREBRO.md) y se ven en el visor
([VISOR_3D.md](VISOR_3D.md)). Ninguno está probado con los brazos reales: el estado
físico y de simulación vigente está en [ESTADO_ACTUAL.md](ESTADO_ACTUAL.md).
