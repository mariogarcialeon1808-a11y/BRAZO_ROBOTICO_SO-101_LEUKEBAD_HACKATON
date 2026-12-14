"""Hall ESI 360°: cose las dos panorámicas del hall en un cilindro de 360°, mejora la imagen y
prepara las dos fotos del recorrido virtual (escaleras y pasillo de columnas).

    python tools/build_hall360.py            (desde visor3d/; necesita numpy y opencv-python)

Entradas (originales, sin tocar), en fotos/hall-esi/:
  panoramica-hall-completa.jpg        2576×888   casi toda la vuelta (≈ 346°)
  panoramica-entrada-y-secretaria.jpg 2576×1440  entrada → secretaría → escaleras → pantalla
  11-escaleras-y-pantalla-de-horarios.jpg, 12-pasillo-de-columnas.jpg   (1512×2016)
Salidas, en assets/:
  hall-esi-360.jpg                    cilindro 360° (proyección cilíndrica, horizonte en la fila HORIZON)
  recorrido-escaleras.jpg, recorrido-columnas.jpg   fotos del recorrido virtual (1200×1600)

Qué hace con las panorámicas
  1. Las dos fotos no se hicieron desde el mismo punto (la B está más cerca de las puertas y de la pantalla):
     no se pueden fundir en todo su solape sin fantasmas. La A casi cierra la vuelta, así que es la base y la B
     solo tapa el hueco (≈ 14°) junto a la secretaría, con dos transformaciones de semejanza ajustadas con
     SIFT en cada borde y fundidas entre sí dentro del hueco, más una compensación de brillo.
  2. Mejora: ampliación ×2 (Lanczos), enfoque en dos escalas, un toque de contraste local y de color. No se
     reduce el ruido (con NLMeans el suelo quedaba pintado): el grano de la foto se parece más a la realidad.
  3. Privacidad: se desenfocan las caras del grupo de la mesa (y la del cartel de la foto 12).
Los números que usa el visor (HALL en index.html) se imprimen al final.
"""
import sys
from pathlib import Path
import cv2
import numpy as np

if hasattr(sys.stdout, 'reconfigure'):          # la consola de Windows usa cp1252 y no conoce → ni °
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / 'fotos' / 'hall-esi', ROOT / 'assets'
S = 2                    # ampliación
DENOISE = 0              # fuerza de la reducción de ruido (0 = ninguna: con 3 el grano de las baldosas se emborronaba y la imagen parecía pintada)
SHARP = (0.6, 0.25)      # enfoque: detalle fino, bordes medianos
CLAHE = 1.2              # contraste local
OUT_NAME = 'hall-esi-360.jpg'
HORIZON = 440            # fila del horizonte en la foto A (px del original): la panorámica está centrada en él
OVL_R, OVL_L = 96, 130   # ancho de los fundidos en el borde derecho e izquierdo de A (px del original)
FACES_A = [              # (x, y, rx, ry) en px de la foto A: cabezas del grupo de la mesa (junto a las puertas de entrada)
    (1826, 385, 20, 26), (1881, 411, 15, 17), (1928, 421, 19, 20), (1965, 421, 15, 18)]
FACE_P12 = (998, 985, 56, 66)        # (x, y, rx, ry) en px de la foto 12: la modelo del cartel de NTT DATA


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def seam_matches(a, b, ax, bx):
    """Pares de puntos (A, B) coherentes entre sí (RANSAC) en las zonas ax (columnas de A) y bx (columnas de B)."""
    sift = cv2.SIFT_create(nfeatures=20000, contrastThreshold=0.02)

    def kp(img, x0, x1):
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        m = np.zeros(g.shape, np.uint8); m[:, x0:x1] = 255
        return sift.detectAndCompute(g, m)
    ka, da = kp(a, *ax); kb, db = kp(b, *bx)
    good = [m for m, n in cv2.BFMatcher().knnMatch(da, db, k=2) if m.distance < 0.8 * n.distance]
    pa = np.float32([ka[g.queryIdx].pt for g in good]); pb = np.float32([kb[g.trainIdx].pt for g in good])
    _, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=5.0)
    return pa[inl.ravel() == 1], pb[inl.ravel() == 1]


def fit_similarity(pa, pb, name):
    """Semejanza A→B (escala, giro, traslación) con las coincidencias de un borde."""
    M = cv2.estimateAffinePartial2D(pa, pb, method=cv2.LMEDS)[0]
    err = np.linalg.norm(pa @ M[:, :2].T + M[:, 2] - pb, axis=1)
    print(f'  borde {name} de A: escala {np.hypot(M[0, 0], M[1, 0]):.3f}, giro {np.degrees(np.arctan2(M[1, 0], M[0, 0])):.2f}°, '
          f'{len(pa)} coincidencias, error medio {err.mean():.1f} px')
    return M


def unsharp(img, sigma, amount):
    return cv2.addWeighted(img, 1 + amount, cv2.GaussianBlur(img, (0, 0), sigma), -amount, 0)


def enhance(img, clahe=1.3, amount=(0.75, 0.35), sat=1.06):
    """Enfoque en dos escalas (detalle fino y bordes medianos), contraste local suave y un toque de color."""
    out = unsharp(unsharp(img, 1.1 * S / 2, amount[0]), 3.0 * S / 2, amount[1])
    lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB)
    l = lab[..., 0]
    l2 = cv2.createCLAHE(clipLimit=clahe, tileGridSize=(16, 6)).apply(l)
    lab[..., 0] = cv2.addWeighted(l, 0.45, l2, 0.55, 0)
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def blur_ellipses(img, ells, scale=1.0, sigma=6.0):
    """Desenfoca elipses (x, y, rx, ry en px de la foto original; scale = ampliación de img)."""
    mask = np.zeros(img.shape[:2], np.float32)
    for x, y, rx, ry in ells:
        cv2.ellipse(mask, (int(x * scale), int(y * scale)), (int(rx * scale), int(ry * scale)), 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), 2.5 * scale)[..., None]
    soft = cv2.GaussianBlur(img, (0, 0), sigma * scale)
    return (img * (1 - mask) + soft * mask).astype(np.uint8)


def build_pano():
    A = cv2.imread(str(SRC / 'panoramica-hall-completa.jpg')); B = cv2.imread(str(SRC / 'panoramica-entrada-y-secretaria.jpg'))
    HA, WA = A.shape[:2]
    print('Ajustando B a los dos bordes de A…')
    seams = [seam_matches(A, B, (2150, WA), (0, 1150)),        # puertas de entrada: A (derecha) ↔ B (izquierda)
             seam_matches(A, B, (0, 700), (1150, B.shape[1]))]   # pantalla y pasillo: A (izquierda) ↔ B (derecha)
    M_R = fit_similarity(*seams[0], 'derecho'); M_L = fit_similarity(*seams[1], 'izquierdo')
    # B no está inclinada igual que A (su horizonte se desplaza ~45 px entre un borde y otro), así que cada borde
    # lleva su propia semejanza y dentro del hueco se pasa suavemente de una a otra
    # circunferencia: el hueco entre el borde derecho de A y su borde izquierdo, medido en B con la escala media
    sR, sL = np.hypot(M_R[0, 0], M_R[1, 0]), np.hypot(M_L[0, 0], M_L[1, 0])
    gap = ((M_L @ [0, HORIZON, 1])[0] - (M_R @ [WA, HORIZON, 1])[0]) / ((sR + sL) / 2)
    C = WA + gap
    print(f'  hueco de A: {gap:.0f} px ({gap / C * 360:.1f}°) → circunferencia {C:.0f} px, f = {C / (2 * np.pi):.1f} px/rad')

    print('Preparando…')
    dn = (lambda im: cv2.fastNlMeansDenoisingColored(im, None, DENOISE, DENOISE, 5, 15)) if DENOISE else (lambda im: im)
    Ad, Bd = dn(A), dn(B)

    OW, OH = int(round(C * S)), HA * S
    u, v = np.meshgrid(np.arange(OW, dtype=np.float32), np.arange(OH, dtype=np.float32))
    xa = (u + 0.5) / S - 0.5; ya = (v + 0.5) / S - 0.5            # coordenadas de A (px) de cada píxel de salida
    xw = np.where(xa < OVL_L + 2, xa + C, xa)                      # desenrollado: el borde izquierdo de A va tras el derecho
    # --- A, ampliada ×2
    mapA = cv2.remap(Ad, np.clip(xa, 0, WA - 1).astype(np.float32), ya.astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # --- B llevada al marco de A: dos semejanzas fundidas en el hueco
    t = smooth((xw - WA) / (C - WA))
    pr = np.stack([M_R[0, 0] * xw + M_R[0, 1] * ya + M_R[0, 2], M_R[1, 0] * xw + M_R[1, 1] * ya + M_R[1, 2]])
    xl_ = xw - C
    pl = np.stack([M_L[0, 0] * xl_ + M_L[0, 1] * ya + M_L[0, 2], M_L[1, 0] * xl_ + M_L[1, 1] * ya + M_L[1, 2]])
    src = (1 - t) * pr + t * pl
    mapB = cv2.remap(Bd, src[0].astype(np.float32), src[1].astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # --- pesos de B: sube en el borde derecho de A, vale 1 en el hueco y baja en el borde izquierdo
    wb = np.where(xw < WA, smooth((xw - (WA - OVL_R)) / OVL_R), np.where(xw <= C, 1.0, 1 - smooth((xw - C) / OVL_L)))
    wb = np.where((xw < WA - OVL_R) | (xw > C + OVL_L), 0.0, wb).astype(np.float32)
    # --- brillo de B igualado al de A en los dos solapes
    def gain(lo, hi):
        sel = (xw >= lo) & (xw <= hi)
        return mapA[sel].reshape(-1, 3).mean(0) / np.maximum(mapB[sel].reshape(-1, 3).mean(0), 1)
    gR, gL = gain(WA - OVL_R, WA - 6), gain(C + 4, C + OVL_L - 20)
    print(f'  ganancia de B (BGR): borde derecho {np.round(gR, 3)}, izquierdo {np.round(gL, 3)}')
    g = (1 - t)[..., None] * gR + t[..., None] * gL
    mapB = np.clip(mapB * g, 0, 255)
    pano = (mapA * (1 - wb[..., None]) + mapB * wb[..., None]).astype(np.uint8)

    print('Desenfocando caras y mejorando…')
    pano = blur_ellipses(pano, FACES_A, scale=S, sigma=7.0)
    pad = 320                                                            # el panorama da la vuelta: se mejora con columnas de más y se recorta
    pano = enhance(np.hstack([pano[:, -pad:], pano, pano[:, :pad]]), clahe=CLAHE, amount=SHARP)[:, pad:-pad]
    OUT.mkdir(exist_ok=True)
    cv2.imwrite(str(OUT / OUT_NAME), pano, [cv2.IMWRITE_JPEG_QUALITY, 88, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    f_out = OW / (2 * np.pi)
    print(f'\nhall-esi-360.jpg: {OW}×{OH}, f = {f_out:.2f} px/rad, horizonte en la fila {HORIZON * S}')
    print(f'  hueco (donde solo hay B): columnas {int(WA * S)}–{OW}  ·  vertical: {np.degrees(np.arctan(HORIZON * S / f_out)):.1f}° arriba, '
          f'{np.degrees(np.arctan((OH - HORIZON * S) / f_out)):.1f}° abajo')
    return dict(W=OW, H=OH, f=f_out, cy=HORIZON * S, gapFrom=WA * S)


def build_tour_photo(name, out_name, faces=()):
    img = cv2.imread(str(SRC / name)); h, w = img.shape[:2]
    if faces: img = blur_ellipses(img, faces, scale=1.0, sigma=14.0)
    img = cv2.resize(img, (1200, 1600), interpolation=cv2.INTER_AREA)
    img = enhance(img, clahe=1.2, amount=(0.5, 0.25), sat=1.05)
    cv2.imwrite(str(OUT / out_name), img, [cv2.IMWRITE_JPEG_QUALITY, 88, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    print(f'{out_name}: {img.shape[1]}×{img.shape[0]}  (original {w}×{h})')


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--denoise', type=float); ap.add_argument('--sharp', type=float, nargs=2); ap.add_argument('--clahe', type=float); ap.add_argument('--out'); ap.add_argument('--only-pano', action='store_true')
    a = ap.parse_args()
    if a.denoise is not None: DENOISE = a.denoise
    if a.sharp: SHARP = tuple(a.sharp)
    if a.clahe is not None: CLAHE = a.clahe
    if a.out: OUT_NAME = a.out
    info = build_pano()
    if a.only_pano: raise SystemExit
    build_tour_photo('11-escaleras-y-pantalla-de-horarios.jpg', 'recorrido-escaleras.jpg')
    build_tour_photo('12-pasillo-de-columnas.jpg', 'recorrido-columnas.jpg', faces=[FACE_P12])
    print('\nPara index.html:', info)
