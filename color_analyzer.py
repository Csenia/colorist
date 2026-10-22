import cv2
import mediapipe as mp
import numpy as np

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

# Индексы ключевых точек MediaPipe FaceMesh (468 точек)
CHEEK_LEFT  = [50, 101, 118, 117, 123, 147]
CHEEK_RIGHT = [280, 330, 347, 346, 352, 376]
FOREHEAD    = [10, 67, 69, 104, 108, 151, 297, 299, 337, 338]
LEFT_EYE    = [33, 133, 159, 145]      # контур левого глаза
RIGHT_EYE   = [362, 263, 386, 374]     # контур правого глаза
HAIR_TOP    = [10, 338, 297, 332, 284] # область над лбом (волосы)


def _median_rgb(image_rgb, points, landmarks, w, h, radius=3):
    """Берём медиану RGB по нескольким точкам — устойчиво к бликам и шуму."""
    samples = []
    for idx in points:
        x = int(landmarks[idx].x * w)
        y = int(landmarks[idx].y * h)
        y1, y2 = max(0, y - radius), min(h, y + radius + 1)
        x1, x2 = max(0, x - radius), min(w, x + radius + 1)
        patch = image_rgb[y1:y2, x1:x2]
        if patch.size > 0:
            samples.append(np.median(patch.reshape(-1, 3), axis=0))
    if not samples:
        return None
    return np.median(np.array(samples), axis=0)


def _rgb_to_lab(rgb):
    """OpenCV LAB: L 0-255, a/b 0-255. Приводим к человеческому виду."""
    rgb_u8 = np.uint8([[rgb]])
    lab = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2LAB)[0, 0]
    return {
        'L': float(lab[0]) * 100.0 / 255.0,   # 0..100
        'a': float(lab[1]) - 128.0,           # -128..127
        'b': float(lab[2]) - 128.0,           # -128..127
        'rgb': [int(c) for c in rgb]
    }


def extract_colors(image_bytes):
    """
    Принимает bytes изображения, возвращает словарь с LAB/RGB
    для кожи, волос и глаз.
    """
    arr = np.frombuffer(image_bytes, np.uint8)
    img_bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise ValueError("Не удалось прочитать изображение")

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    h, w = img_rgb.shape[:2]

    results = face_mesh.process(img_rgb)
    if not results.multi_face_landmarks:
        raise ValueError("Лицо не обнаружено. Загрузите чёткое фото анфас.")

    lm = results.multi_face_landmarks[0].landmark

    # Кожа: щёки + лоб
    skin_pts = CHEEK_LEFT + CHEEK_RIGHT + FOREHEAD
    skin_rgb = _median_rgb(img_rgb, skin_pts, lm, w, h, radius=4)

    # Волосы: берём пиксели чуть выше линии роста волос
    hair_rgb = _median_rgb(img_rgb, HAIR_TOP, lm, w, h, radius=2)
    # Сдвигаем вверх — область над лбом это ещё лоб. Возьмём выше.
    top_y = int(lm[10].y * h) - int(0.06 * h)
    top_y = max(0, top_y)
    cx = int(lm[10].x * w)
    if 0 <= top_y < h and 0 <= cx < w:
        patch = img_rgb[max(0, top_y - 5):top_y + 5, max(0, cx - 20):cx + 20]
        if patch.size > 0:
            hair_rgb = np.median(patch.reshape(-1, 3), axis=0)

    # Глаза: радужка — центр между контурами
    eye_pts = LEFT_EYE + RIGHT_EYE
    eye_rgb = _median_rgb(img_rgb, eye_pts, lm, w, h, radius=2)

    if skin_rgb is None:
        raise ValueError("Не удалось извлечь цвет кожи")

    return {
        'skin':  _rgb_to_lab(skin_rgb),
        'hair':  _rgb_to_lab(hair_rgb) if hair_rgb is not None else None,
        'eye':   _rgb_to_lab(eye_rgb)  if eye_rgb  is not None else None,
    }