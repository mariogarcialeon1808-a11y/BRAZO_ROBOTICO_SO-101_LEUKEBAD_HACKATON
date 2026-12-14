# Visor 3D del robot guía (Gesture Guide)

Página única `index.html` con Three.js 0.160.0 cargado por importmap desde jsDelivr. Sin build.
Probar con `python -m http.server 8000` en esta carpeta y abrir http://localhost:8000/.

## Dónde está cada cosa en index.html
- `P` — fichas de cada pieza (título, texto, specs, etiqueta `today` / `concept` / `both`).
- `INDEX` — chips de la barra inferior por modo (`concept`, `today`).
- `kiosk` — cuerpo del concepto hecho con primitivas: `base`, `column`, `shoulders`, `head`.
- `buildArm(side)` — monta un SO-101 desde `so101-model.json`; `side` es `R` (x negativa) o `L`.
  Cada eslabón se etiqueta como `R:link-upper`, etc. (`LINK_PART`).
  Modificaciones del concepto: carcasas (`cover`), puntero LED en `arm.tip` (marco gripperframe).
- `REST`, `OPEN` — poses en radianes. Con todo a 0 el brazo superior va vertical y el antebrazo hacia delante;
  `shoulder_lift` + inclina hacia delante, `elbow_flex` + baja el antebrazo, `wrist_flex` + baja la mano.
- `solveIK` / `aimAt` — IK por CCD sobre `shoulder_pan, shoulder_lift, elbow_flex, wrist_flex`, con los límites del MJCF.
- `DEMO` — guion de la demo (tiempos, subtítulo, palabra clave, mirada, acción).
- `drawFace` — pantalla de la cara (ojos + subtítulos) en un canvas.
- Escala de brazos en el concepto: 1.55 (`layoutArms`).
- Modo foco (clic = ampliar y elegir pieza): `GROUPS` por `groupOf(part)` → `armR`, `armL`, `head`, `body`, `base`.
  Primer clic en un grupo → `enterFocus` (zoom con `frameGroup`, resto atenuado con `applyGhost`, ficha del grupo con la lista de piezas).
  Siguientes clics → `selectPiece` (cada STL del MJCF: `arm.pieces` / `pieces`, 17 por brazo) o `select` (partes del quiosco).
  Esc o clic en vacío retroceden un nivel (`stepBack`): pieza → grupo → robot completo (la cámara vuelve a `preFocusCam`).
  Nombres de pieza en `PIECE_INFO`/`SERVO_NAME`; un servo mueve la articulación del eslabón hijo (`pc.drives`), calculado del árbol, no escrito a mano.
  Resaltado pintado desde estado (`paint`: hover suave, selección fuerte); no tocar `emissive` a mano.

- Casos de uso (pestañas Museo · Astronomía · Universidad, `setCase`): cambian entorno, contenido de la pantalla del robot (`screenMode`: `face` | `sky` | `map`), chips (`INDEX_CASE`), fichas (`CASE_P`), demo (`DEMOS`; la de Universidad es `DEMO_UNI`) y estilo del puntero (`setPointerStyle`: LED amarillo o láser verde). El escenario lo fija el caso: Museo y Universidad ya no comparten selector «Escenario» (se quitó): Museo = estudio, Astronomía = cielo, **Universidad = hall de la ESI en 360°** (`hallActive() = useCase === 'uni'`).
  - Astronomía: `SKY_OBJ` guarda estrellas reales (AR/Dec J2000 aprox.) que `skyAt` coloca para una noche de invierno a 46° N (`SKY_LAT`, `SKY_LST`). Ejes: sur = +z (hacia donde mira el robot), este = +x. `skyPointCore` apunta y `arm.beam` llega hasta la cúpula; `arm.dot` marca el punto. El láser solo se ve en modo Concepto, como el LED.
  - Universidad = hall de la ESI + campus (fusionados). Datos de ejemplo en `universidad.json`, que se sustituyen sin tocar código: `mapa.edificios` (x, y, w, h en metros), `mapa.quiosco` (dónde está el robot) y `temas` (claves → respuesta). Cada tema puede llevar `sala` (id de una zona del hall: `secretaria`, `exposicion`, `planos`, `salida`, `aulas`) o `lugar` (edificio del campus). Con `sala`, `showTopic` → `hallGo`: la sala gira, el brazo señala el sitio real y la pantalla enseña sus fotos (o el recorrido, en `aulas`). Con `lugar`, la pantalla muestra el mapa con el edificio resaltado (`uniSel`) y el brazo señala la salida del hall con un cartel de texto. Mapa: arriba = −z (detrás del robot), derecha = +x. La pantalla es táctil (`screenTouch`).
  - `controls.maxDistance`, `maxPolarAngle` y `camera.fov` cambian en Astronomía: OrbitControls recorta la cámara si la vista pedida los incumple.

- Aeropuerto (4.ª pestaña, `useCase === 'air'`, `screenMode: 'air'`): terminal clara y limpia con datos inventados, en `AIR` (bloque `AIR-2D` de `index.html`: `areas` y `links` del plano, `kiosk` = dónde está el robot, `dest` = destinos con su `route`, `say`/`key`, `pin` y `tour`; 1 unidad del plano = `AIR.m` m). Arriba del plano = norte = lo que queda detrás del robot.
  - Escena (`airG`, `applyScenery`): fondo y suelo claros (losetas de 1,2 m que se funden con el fondo), anillo ámbar en el sitio del robot y una señal de pie por destino (`airSignDraw`: pictograma, nombre, metros y minutos, flecha con el rumbo real). Las señales están en el rumbo del destino visto desde el robot (`d.bearing`), con el arco comprimido ×0,78 para que quepan (`d.base`, `AIR_R`). Elegir un destino: chip `air:<id>`, clic en la señal o toque en el plano → `airPick` → `airGo` (el brazo señala la señal, se ilumina, chevrones por el suelo hasta ella, la pantalla enseña el plano). Con `auto` (lo que lanzan chips, clics y toques) el recorrido empieza solo a los 3,6 s (`airAuto`, `airTick`). Puntero ámbar (`setPointerStyle`). `body.air` (botones de cristal opacos sobre fondo claro) y `body.hall` (texto legible) se ponen a la vez.
  - Pantalla del robot: `drawAirMap` (plano con la zona resaltada, ruta animada, chincheta, «Usted está aquí», tiempo y metros a pie a 80 m/min) y, en el recorrido, `drawTour` con `T.air`: los pasillos de la ruta (`d.tour[]`: `kind`, `board` = cartel colgante, `title`, `say`/`key`, `dur`, `turn` = curva de la ruta dibujada sobre la imagen, `end`) y encima el **minimapa** (`airInset`: ruta entera tenue, tramo recorrido, punto que avanza, destino). El recorrido baja los brazos (`airTourStart`) y la cámara se acerca a la pantalla (`tourCamera(1.35)`); `tourEnd` vuelve a la vista ancha.
  - Los pasillos son **ilustraciones**, no fotos: `airCorridor(kind, board)` los dibuja en canvas con perspectiva de un punto (`AIR_SCENES`: `hall`, `checkin`, `security`, `concourse`, `gates`, `baggage`, `exit`; módulos de pared `MOD`) y `airLoad` los convierte en imagen la primera vez que se abre el caso (uno cada 60 ms). Para poner fotos reales basta con asignar `s.image = Image` a cada paso. La nota de crédito (`#airCredit`) lo dice.
  - Demo (`DEMOS.air`, ≈ 59 s): saluda, señala facturación y seguridad con el plano, las puertas con plano + recorrido de tres pasillos con minimapa, y las cintas de equipajes con plano + recorrido. `#aeropuerto` y `#aeropuerto-<destino>` abren el caso (y señalan el destino). Pestaña «Aeropuertos» del catálogo: `"demo": "air"` en `casos-de-uso.json`.
  - Probar sin navegador conectado: Edge sin cabeza (`msedge --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=… --screenshot=…`) contra `python -m http.server`; el reloj virtual avanza poco, así que para ver un instante de la demo conviene una copia temporal de `index.html` que llame a `tickDemo`/`tourTick`/`airTick` en bucle antes de `frame()` (no se deja en el repositorio).

- Interfaz (HUD): arriba a la izquierda `#brand` (logotipo = la cara del robot en SVG, nombre, línea y `brandP`) y,
  debajo, `#cases` «Para qué» (Museo, Astronomía, Universidad con icono + «Casos de uso»), colocado con `--brand-b`
  (ResizeObserver `hudRO`, que también mide `--cases-b` para `#ask` y la ayuda en el móvil). Arriba a la derecha una
  sola barra `#modes`: grupos etiquetados «Versión» (`mConcept`/`mToday`/`mFuture`) y «Escenario» (`#scenery`), botones
  de icono `.ib` con rótulo en `data-tip` (`tExplode`, `tHelp`) y `tDemo` (`.cta`, el único amarillo; con la demo en
  marcha pasa a «Parar» solo con CSS por `aria-pressed`). Ayuda: tarjeta `#hint` (texto en `#hintText`, que cambian
  `hintText()`), visible la primera vez; cerrarla se recuerda en `localStorage` (`gesture-guide.ayuda`, con try/catch).
  Barra de abajo `#index` agrupada por `igroup` en el orden `IGROUPS` (Destinos, Cielo, Piezas, Gestos, Escena) con
  rótulos `.ilab`, y un difuminado (`indexFade`) en el lado que aún tiene más. En escritorio (≥ 761 px) los botones van
  en vertical: `#cases` es una columna de 214 px bajo la marca y `#modes` otra en el borde derecho; la ficha `#drawer`
  se abre de arriba abajo por encima de esa columna (z-index 6) para no tapar al robot. En el móvil la barra `#modes`
  baja encima de las piezas, en horizontal, y se ocultan rótulos e iconos de caso.
- Aspecto del estudio: fondo `studioBg` (degradado radial con algo de ruido, como textura de fondo; Astronomía y el hall
  usan color liso `bgColor`), suelo satinado que se funde con el fondo (`floorFade` como alphaMap, `renderOrder` −1),
  anillos de medida más tenues, sombra de contacto `studioBlob` y viñeta CSS en `#stage::after`.

- «Cerebro» (botón `tBrain` junto a «Casos de uso»): abre `cerebro.html` en una pestaña nueva (`window.open`, nombre `gesture-guide-cerebro`).
  Es una página aparte, también con Three.js 0.160 por importmap: fondo negro y un cerebro holográfico de puntos (hemisferios, lóbulos temporales,
  cerebelo y tronco, muestreados con más densidad en los surcos; brillo de contorno, línea de barrido, bloom con `UnrealBloomPass`, proyector de anillos
  debajo). Cada parte abre una sección (`REG`): frontal = estructura multicapa, parietal = agentes y orquestador, temporal = memoria · bóveda de Obsidian
  (la base de datos), occipital = un ejemplo («¿Dónde está la secretaría?»), cerebelo y tronco = principios y seguridad. Se abren pinchando el cerebro
  (raycast sobre los puntos, atributo `aRegion`), sus etiquetas o la barra de abajo; el panel de la derecha trae el contenido (HTML estático de las
  secciones `sec-*`, el que antes estaba en el diálogo de `index.html`), con «Anterior/Siguiente» y Esc. Con el panel abierto la cámara se desliza de
  lado (`panelShift`; un view offset rompería el bloom). Dentro, los agentes son nodos (`NODES`) unidos por fibras curvas (`EDGES`); puntos de luz
  con estela (`send`, `tickPackets`) repiten un turno de conversación (`TURNS`/`script`, tres preguntas que se alternan) y un registro abajo a la
  izquierda lo cuenta; además hay tráfico de fondo más tenue. «Verlo en el visor» manda al visor que la abrió al hall señalando la secretaría y
  cierra la pestaña (sin visor detrás, abre `index.html#secretaria`). `cerebro.html#memoria` (u otra parte) la abre directamente. Es una propuesta:
  cada capa lleva «En el prototipo» / «En parte» / «Propuesta» y una línea «Hoy:»; al cambiar el prototipo, actualizar esas líneas en `cerebro.html`.

- Catálogo de casos de uso (botón `tUses` «Casos de uso» junto a las pestañas de caso; diálogo `#uses` sobre la escena):
  ideas de dónde puede trabajar el robot, en `casos-de-uso.json` (`sectores[]` → `id`, `nombre`, `casos[]` → `titulo`,
  `texto`, `demo` opcional: `museum` | `astro` | `uni` | `hall`). Se carga al abrirlo por primera vez (`openUses`);
  buscador sin acentos (`fold`), filtro por sector (`usesSector`) y, en los que tienen `demo`, un botón que abre ese
  caso en el visor y arranca su demo (`openUseDemo`; `hall` y `uni` abren el mismo caso Universidad). Esc lo cierra antes que `stepBack`. Para añadir ideas basta con editar el JSON.

- Pestañas del diálogo de casos de uso (`#usesTabs`, `setUsesTab`, `usesTab`; flechas ← → entre pestañas): «Demos» (`#usesDemos`, el catálogo de
  arriba) y «Diagrama» (`#usesDiagram`). Hay sitio para una tercera opción: añadir otro `role="tab"` con `data-tab` y su panel. Con «Diagrama» el diálogo
  se agranda (`#uses.wide`) y lleva dentro `casos-de-uso-uml.html?embed&caso=<caso>` en un iframe (se crea la primera vez); el botón `usesUml` («Pestaña nueva»,
  solo visible en esa pestaña) lo abre aparte (`gesture-guide-uml`). En modo `embed` (`EMBED`, clase `body.embed`) la página oculta «Visor» y el título,
  «Verlo en el visor» usa `window.parent.__gg` y cierra el diálogo (`__gg.closeUses`), y Esc sin nada seleccionado cierra el diálogo.
- Diagramas UML de casos de uso (`casos-de-uso-uml.html`, dentro de la pestaña «Diagrama» o en su propia pestaña): **uno por caso del visor**
  (Universidad `uni`, Museo `museum`, Astronomía `astro`, Aeropuerto `air`), con un selector arriba (`#dgSw`, `setDiagram`). Se abre el del caso activo:
  el visor crea el iframe con `?embed&caso=<useCase>` y, si ya existe, le manda `postMessage({ gg: 'uml', caso })` al cambiar de pestaña. `#<caso>` o
  `#<caso>/<id del caso de uso>` abre uno concreto; `?check` pinta una lista de las líneas que cruzan un caso de uso (la mira quien edite los datos).
  Todo se dibuja desde los datos del script: `DG.<caso> = { tab, kicker, name, actors, ucs, rels }`.
  - Rejilla: cuatro columnas (`G.COL`) × filas (`rowY`). Columna 0 = lo que quiere el visitante, 1 = lo que necesita (`include`) y sus extensiones,
    2 = servicios más internos y extensiones, 3 = casos del personal. Cada caso se coloca con `col` y `row`. Las relaciones `include`/`extend` solo unen
    columnas vecinas (curvas que salen y entran en horizontal, sin cruzar óvalos); para que no se crucen entre sí, el orden de las filas de destino debe
    seguir el de las filas de origen. Los actores secundarios llegan por los carriles libres entre filas y columnas (`route`); si una recta no cruza nada,
    va recta. Los herederos del actor principal se colocan abajo.
  - `act`/`sys` = actores (`sys` = «sistema», con `sub`), `uc(id, nombre, col, row, descripción, flujo, opciones)`; opciones: `abstract`, `cond` (condición
    de la extensión, completa) y `cs` (corta, para el diagrama), `pre`/`post` (pre y postcondición), `plan: true` (**propuesta**: trazo discontinuo y etiqueta
    «aún no está en el visor»; sin `plan` = diseño del proyecto o cosa que el visor ya enseña), `viewer: { case, zona|tema|dest|sky|demo }` = qué abrir en
    el visor (botón «Verlo en el visor»). `COMMON` + `use(clave, col, row, opciones)` reúnen los casos que se repiten (detectar, entender, anotar, idioma,
    accesible, valorar, revisar, calibrar, parada…). `R.inc`, `R.ext`, `R.asc`, `R.gen` (entre actores), `R.genuc` (entre casos; se agrupan en un bus a
    la izquierda con un solo triángulo) escriben las relaciones. El panel de especificación saca solo los puntos de extensión de cada caso base.
  - «Verlo en el visor»: en el visor que lo abrió (`window.parent` o `window.opener`: `setCase` + `hallZone`/`showTopic`/`airPick`/`pointSky`/`startDemo`) o,
    si no hay, en `index.html#zona-<id>`, `#tema-<id>`, `#aeropuerto[-<destino>|-demo]`, `#astronomia[-<astro>|-demo]` o `#museo[-demo]`.
  - Rueda = zoom, arrastrar = mover, fondo claro u oscuro (el estilo va dentro del SVG) y «Descargar SVG» (un archivo por diagrama).
  - Comprobar sin navegador conectado: `msedge --headless=new --disable-gpu --window-size=2200,1300 --screenshot=… "file:///…/casos-de-uso-uml.html#air"`
    (no hace falta servidor) y `--dump-dom …?check`.
- Concepto futuro (pestaña `mFuture`, `mode === 'future'`): humanoide fijo (peana, cintura, torso, cuello giratorio, cabeza con pantalla) en el grupo `fut`; no camina ni rueda.
  - Brazos humanoides: `buildHumanArm` crea cadena `shoulder_pan → shoulder_lift → elbow_flex → wrist_flex → wrist_roll` con los mismos nombres que el SO-101, así que `solveIK`, `aimAt`, poses, deslizadores, casos de uso y láser funcionan igual. Cero = brazo colgando. `arms` es el par activo: `setMode` alterna entre `so101Arms` y `humanArms`.
  - Mano de cinco dedos con tres grupos de movimiento (`thumb`, `index`, `fingers` = medio+anular+meñique acoplados): `HAND_POSES` (`relaxed`, `point`, `open`, `grasp`) y `HUMAN_POSES` (`rest`, `open`, `reach`, `wave`; convención del brazo derecho, `setPose` refleja pan y roll). Las falanges siguen a su articulación con `joint.follow`. El puntero/láser sale de la yema del índice.
  - Partes y fichas: ids `f-head`, `f-torso`, `hR:upper`…; piezas del brazo en `HP` (9 por brazo, `pc.meshes` con varias mallas). Gestos por chip: `gesture('open' | 'point' | 'wave' | 'grasp')`.
  - Todo es propuesta de diseño sin cifras de rendimiento (`FUT_NOTE`). Longitudes del brazo en `HUM`.

- Hall ESI 360° (escenario del caso Universidad; `applyScenery` reúne fondo, niebla, luces, reflejos, límites de cámara y objetivo
  según el caso; `viewFor(mode, demo)` da la vista de cada caso/versión).
  - Imagen: `assets/hall-esi-360.jpg` (5415 × 1776), cilindro de 360° hecho por `tools/build_hall360.py` con dos panorámicas del
    móvil (`fotos/hall-esi/panoramica-*.jpg`). La A (2576 × 888) casi cierra la vuelta (346°); la B (2576 × 1440) solo tapa el hueco de
    ≈ 17° junto a la secretaría. No se hicieron desde el mismo punto (la B está más cerca de las puertas y de la pantalla): el
    script ajusta con SIFT una semejanza en cada borde de A, pasa de una a otra dentro del hueco, iguala el brillo y funde 96/130 px.
    Ahí el techo ondula un poco. Proyección cilíndrica: columna = `xRef` + `f`·guiñada, fila = `cy` − `f`·tan(elevación); `f` = W/2π,
    horizonte en la fila 880 (el centro de la foto A), ±45° arriba y abajo. Mejora: ampliación ×2 (Lanczos), enfoque en dos
    escalas, contraste local y color; sin reducción de ruido (con NLMeans las baldosas quedaban pintadas). Caras difuminadas en la
    imagen (grupo de la mesa) y en la foto 12 (cartel). Para otra panorámica: repetir el script y copiar `W`, `H`, `f`, `cy`.
  - `HALL`: `xRef` (columna que mira de frente con guiñada 0: las puertas de cristal, donde está el robot), `camH` 1,40 m (las baldosas de 28 × 14 cm
    salen de su tamaño), `ceil`, `room` (caja proxy ±9 m), `dist` 3 m (el robot está **fijo** a esa distancia del punto de la foto, mirando a las
    puertas), `tilt` 7°, `stop` = [300, 4900] (columnas del cilindro que se pueden ver: fuera queda la costura entre las dos panorámicas, donde el techo,
    el mostrador y el tabique de la secretaría salen curvados; `yawStop` es lo mismo en radianes). La imagen se proyecta desde el punto de la foto sobre la caja
    (`hallMat`, ShaderMaterial en coordenadas propias de la geometría; `textureGrad` con las derivadas del `u` sin salto del `atan`; encima y debajo del cilindro,
    baldosas en el suelo y el color difuminado del borde). `hallPx(l)` = punto de la sala → píxel; `hallPoint3D(u, v)` = píxel → punto; `hallRayPixel(o, d)` = rayo
    del visor → píxel. Marco de la sala: origen en el suelo bajo el punto de la foto, x derecha, y arriba, −z = `xRef`; la sala no gira. Sombras: `shadowCatcher`,
    `bodyBlob`. Reflejos: `hallEnvBuild` (PMREM de la sala vista a la altura del pecho, una vez).
  - Mirar alrededor: el robot y el hall están quietos; lo que gira es la **vista**, desde el punto de la foto. En reposo (`hallIdle()`: sin vuelo, foco ni
    primer plano) OrbitControls tiene su objetivo a `HALL_EPS` = 1 cm delante de la cámara (`hallLooking`), así que arrastrar gira la vista sobre sí misma, con
    `rotateSpeed` −0,22 (la imagen sigue al dedo), sin zoom ni desplazamiento. `hallLimits` limita la inclinación (±`tilt`, por el ángulo polar) y `hallYawStep`
    saca del objetivo la guiñada (`hallYaw`, continua: puede pasar de 180°, cosa que el azimut de OrbitControls no admite) y el cabeceo, aplica el tope
    (`hallYawRange`: toda la vista, ± la mitad del ángulo horizontal de la lente, dentro de `stop`), hace los giros animados (`hallTurn`) y devuelve la cámara al
    punto de la foto. La rueda cambia la lente (`hallZoomK`, 0,5–1), no mueve la cámara. Los vuelos (`flyTo`) necesitan un objetivo real: `hallFar` lo pone a
    3 m (`HALL_D`) en la misma dirección al empezar y al acabar. `hallView(m)` = punto de la foto mirando a `hallYaw` (a 0, al pecho del robot); `hallLook` vuelve.
    `hallFov` cierra la lente hasta que la vista, inclinada a sus límites y en las tres versiones, no sale de las filas de la imagen.
  - Destinos (`HALL.zones`: `u`, `v` = píxel del lugar, `rho` = su distancia al punto de la foto (de dónde toca el suelo); `at` y `th` salen
    de ahí; `rect` = zonas pinchables de la imagen; `imgs` = fotos del sitio; `say`/`key`; `where`; `tour` = recorrido). Secretaría,
    exposición, planos de las plantas, salida y aulas. Chips `zone:<id>` al principio de la barra, clic en la imagen (`hallZoneAt`),
    panel de preguntas (`hallGo`) o demo. `hallPointAt(id, { pin, photos, label })`: gira la vista (`hallZoneYaw`: se inclina hasta 26° hacia el lado del
    sitio, de modo que el robot sigue a la vista y el brazo señala hacia allí; la salida, que está detrás del visitante, es la excepción: la vista da la vuelta
    para enseñarla), el brazo más cercano apunta con `aimAt` al sitio real, esté o no en pantalla (la secretaría queda fuera del tope), y, con `pin`,
    `hallAnchor` busca el punto más lejano de esa dirección donde cabe el cartel con las fotos (`.lbl.pin.photo`); sin `pin` (recorridos, campus) el haz llega al sitio. `hallClear` lo quita todo.
  - Recorrido virtual (`HALL.tours.aulas`; `tourStart`, `tourTick`, `tourEnd`, `tourCamera`; `drawTour` en la pantalla del robot): fotos reales de la
    ruta (`assets/recorrido-escaleras.jpg` y `-columnas.jpg`, de las fotos 11 y 12) como una ventana que avanza por la foto
    (`from` → `to`: centro y zoom), con la ruta (`route`, en 0..1 de la foto) dibujada y chevrones que corren por ella, fundido al «cruzar»
    entre pasos, puntos de progreso y barra como en un vídeo. La cámara se acerca a la pantalla (`hallClose = true`; en las tres versiones) y vuelve
    al terminar (`tourEnd` → `hallLook`). En la demo lo cierra el guion; si lo lanza un chip o una pregunta (`auto`), se cierra solo.
  - Demo (`DEMO_UNI`): saluda, gira por secretaría, exposición, planos y salida, responde por la biblioteca con el mapa, y enseña el camino a las aulas con el
    recorrido. Cada paso pone `pointTimer = 0` (el temporizador de un tema no debe borrar los pasos siguientes).
  - Ficha del escenario: `P.hall` (etiqueta `concept`), chip «Hall ESI» en `INDEX.concept` y añadido por `buildIndex` en las demás vistas mientras el hall está activo.
- La ficha (`#drawer`) empieza debajo de la barra de modos aunque esta ocupe dos filas: `--modes-b`, medido con un ResizeObserver.

- Rendimiento (las dos páginas): resolución como mucho ×1,5 y adaptativa (`perfTick`: si una imagen tarda más de 26 ms de media, baja
  0,25 hasta ×1); si el navegador pierde el contexto WebGL (poca memoria), sale un aviso y la página se recarga (`webglcontextlost`).
  Visor: las sombras eran lo más caro (los brazos se dibujan otra vez en el mapa de sombras): mapa de 1024 y `shadowMap.autoUpdate = false`,
  recalculado una imagen de cada tres; la pantalla del robot se redibuja a 30 Hz (`faceClock`). Medido en el hall: de ≈ 14 ms a ≈ 3 ms por imagen.
  Cerebro: ≈ 35 000 puntos, bloom a media resolución y con `composer.setPixelRatio(1)`, y el raycast sobre los puntos solo cuando se mueve el
  ratón o la cámara (≈ 12 veces por segundo). ≈ 7 ms por imagen.

## Reglas
- No inventar cifras técnicas: los datos salen del README del repo (`../README.md`) y del MJCF.
- Mantener la atribución del SO-101 (TheRobotStudio, Apache 2.0).
- Textos de la interfaz en español.
- Fotos: nunca usar una en la que se reconozca la cara de alguien sin avisar; difuminarla en la versión de `assets/`
  y dejar el original sin tocar en `fotos/`.
