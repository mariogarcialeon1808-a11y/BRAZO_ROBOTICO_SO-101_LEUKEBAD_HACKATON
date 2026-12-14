# Visor 3D · Gesture Guide

Visor interactivo del robot guía en Three.js: los brazos son el SO-101 real (mallas y
cinemática de `../src/so101er/mujoco_modelo`), con piezas pinchables, vista explosionada,
demo de gesto y cinemática inversa al hacer clic en el cuadro.

## Abrirlo

No funciona con doble clic: carga `so101-model.json` por red. Desde esta carpeta:

```
python -m http.server 8000
```

y abre http://localhost:8000/

## Archivos

- `index.html` — todo el visor (escena, piezas, fichas, demo, IK).
- `cerebro.html` — se abre en una pestaña nueva con el botón «Cerebro»: un cerebro holográfico en 3D cuyas partes abren la arquitectura propuesta (capas, agentes, memoria en Obsidian, un ejemplo y principios), con puntos de luz que representan a los agentes hablándose.
- `casos-de-uso.json` — catálogo de casos de uso que se abre con el botón «Casos de uso» (ideas; se amplía editando el JSON).
- `casos-de-uso-uml.html` — diagramas UML de casos de uso del robot, uno por caso (Universidad, Museo, Astronomía y Aeropuerto; actores, «include», «extend», herencia, propuestas marcadas a trazos), con la especificación de cada caso; se abre desde «Casos de uso» → «Diagrama UML» y se puede descargar en SVG.
- Caso «Aeropuerto»: terminal de ejemplo con plano, minimapa y pasillos ilustrados; sus datos (`AIR`) están dentro de `index.html`.
- `universidad.json` — datos de ejemplo de la Universidad: mapa del campus y temas (cada tema apunta a un sitio del hall con `sala` o a un edificio con `lugar`).
- `so101-model.json` — árbol de cuerpos del MJCF + mallas STL reducidas (base64).
- `tools/pack_so101.py` — regenera el JSON desde `../src/so101er/mujoco_modelo`
  (`pip install trimesh fast-simplification`).
- `assets/hall-esi-360.jpg` — panorama de 360° del hall de la ESI (dos panorámicas cosidas y mejoradas), el fondo del caso «Universidad».
- `assets/recorrido-escaleras.jpg`, `assets/recorrido-columnas.jpg` — fotos del recorrido virtual hacia las aulas que enseña la pantalla del robot.
- `assets/hall-esi-{secretaria-1,secretaria-2,exposicion,planos,salida}.jpg` — fotos de los destinos que señala el robot.
- `tools/build_hall360.py` — coser y mejorar las panorámicas (`pip install numpy opencv-python`).
  Créditos en `assets/CREDITOS.md`; originales en `fotos/hall-esi/`.

Brazos: modelo SO-101 de TheRobotStudio/SO-ARM100 (Apache 2.0, ver `../licenses`).
