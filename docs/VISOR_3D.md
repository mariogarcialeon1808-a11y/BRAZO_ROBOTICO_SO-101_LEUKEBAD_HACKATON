# Visor 3D del robot guía (`visor3d/`)

Estado a 14 de diciembre de 2026. Describe la carpeta `visor3d/`, añadida al
repositorio en esta revisión.

## Qué es y qué no es

Página estática en Three.js 0.160.0 (importmap desde jsDelivr, sin build) que
enseña el concepto de robot guía con los brazos SO-101: mallas y cinemática
empaquetadas desde `src/so101er/mujoco_modelo` con `visor3d/tools/pack_so101.py`.

Es una herramienta de **presentación y demostración**:

- No se conecta al controlador, al USB, a los brazos ni a una simulación MuJoCo en
  marcha. Solo carga tres JSON estáticos locales (`so101-model.json`,
  `casos-de-uso.json`, `universidad.json`).
- Su cinemática inversa (CCD sobre `shoulder_pan`, `shoulder_lift`, `elbow_flex` y
  `wrist_flex`, con los límites del MJCF) sirve para animar las demos. No es entrada
  de ninguna decisión del robot físico ni del simulado, de acuerdo con la regla de
  control exclusivamente sensorial de `AGENTS.md`.
- No aporta cifras de rendimiento. El «concepto futuro» (humanoide con manos de
  cinco dedos) es una propuesta de diseño.

## Abrirlo

No funciona con doble clic porque carga `so101-model.json` por red. Desde
`visor3d/`:

```powershell
python -m http.server 8000
```

y abrir <http://localhost:8000/>.

## Qué contiene

| Parte | Archivo | Resumen |
| --- | --- | --- |
| Visor | `index.html` | Escena, piezas pinchables (17 por brazo), vista explosionada, demo de gesto y cinemática inversa. Tres versiones: concepto, hoy y futuro. |
| Casos | `index.html` | Cuatro pestañas: Museo, Astronomía, Universidad y Aeropuerto. Cada una cambia escenario, pantalla del robot, puntero y demo. |
| Cerebro | `cerebro.html` | Cerebro holográfico en 3D cuyas partes abren la arquitectura propuesta. Ver [ARQUITECTURA_CEREBRO.md](ARQUITECTURA_CEREBRO.md). |
| Casos de uso | `casos-de-uso.json` | Catálogo de ideas por sector. Ver [CASOS_DE_USO.md](CASOS_DE_USO.md). |
| UML | `casos-de-uso-uml.html` | Un diagrama de casos de uso por caso del visor, descargable en SVG. |
| Datos de la Universidad | `universidad.json` | Mapa del campus y temas de ejemplo; se sustituyen sin tocar código. |
| Modelo | `so101-model.json` | Árbol de cuerpos del MJCF y mallas STL reducidas (base64). |
| Herramientas | `tools/` | `pack_so101.py` (regenera el modelo) y `build_hall360.py` (cose el panorama). |

## Hall de la ESI en 360°

Es el escenario del caso Universidad. `assets/hall-esi-360.jpg` (5415 × 1776) se
genera con `tools/build_hall360.py` a partir de dos panorámicas hechas con el móvil
para el proyecto. El robot y el hall están quietos; lo que gira es la vista. Cada
destino (secretaría, exposición, planos de las plantas, salida, aulas) tiene fotos
propias, y el robot señala el sitio real con el brazo más cercano. El recorrido a las
aulas usa fotos reales de la ruta.

Las panorámicas no se hicieron desde el mismo punto, así que la imagen conserva una
costura donde el techo ondula; el visor no deja mirar hacia ella (`HALL.stop`).

## Fotos, privacidad y licencias

- `visor3d/assets/` lleva las imágenes que usa el visor. Las caras reconocibles están
  difuminadas (grupo sentado a la mesa, cartel «Aula NTT DATA-UCLM»). El detalle de
  cada imagen está en `visor3d/assets/CREDITOS.md`.
- `visor3d/fotos/` guarda los **originales sin tocar**, con esas caras sin difuminar.
  **No se sube a Git** (está en `.gitignore`), igual que las imágenes de la obra.
  Quien quiera regenerar el 360° con `build_hall360.py` necesita tener esos
  originales en `visor3d/fotos/hall-esi/`.
- La licencia de las fotos hechas para el proyecto está **pendiente** de que la indique
  su autor. `assets/hall-esi.jpg` (ya no se usa) deriva de una foto de Wikimedia
  Commons con licencia CC BY-SA 4.0; su atribución está en `CREDITOS.md`.
- Regla de la carpeta: no usar una foto en la que se reconozca a alguien sin avisar,
  difuminarla en `assets/` y dejar el original en `fotos/`.

## Datos de ejemplo

Los datos de la Universidad (`universidad.json`) y del Aeropuerto (bloque `AIR` de
`index.html`) son inventados: sirven para la demostración y deben sustituirse por los
reales antes de usarlos con público. En la Astronomía, las posiciones de las
estrellas son aproximadas (AR/Dec J2000) para una noche de invierno a 46° N.

## Rendimiento

Resolución como mucho ×1,5 y adaptativa. En el hall, el coste por imagen bajó de unos
14 ms a unos 3 ms (sombras recalculadas una imagen de cada tres, pantalla del robot a
30 Hz). El cerebro dibuja unos 35 000 puntos a unos 7 ms por imagen. Son medidas de
desarrollo en un equipo concreto, no una garantía.

## Atribución

Brazos: modelo SO-101 de TheRobotStudio/SO-ARM100, Apache 2.0
(`licenses/SO-ARM100-Apache-2.0.txt` y `THIRD_PARTY_NOTICES.md`). Mantener la
atribución en cualquier cambio del visor.
