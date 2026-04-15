import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)


def process_image(image_bytes: bytes) -> bytes:
    """
    Pipeline de preprocesamiento de imágenes con OpenCV para mejorar la calidad del OCR.
    Retorna bytes PNG de la imagen procesada.
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("No se pudo decodificar la imagen. Verifique que el archivo sea válido.")

    # 1. Escala de grises
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 2. Threshold adaptativo Gaussiano para binarización
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # 3. Detectar contornos y buscar el cuadrilátero más grande (perspectiva del documento)
    contours, _ = cv2.findContours(
        cv2.bitwise_not(binary), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    corrected = gray  # fallback si no se detecta documento
    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)
        img_area = img.shape[0] * img.shape[1]

        # Solo aplicar corrección de perspectiva si el contorno ocupa al menos 20% de la imagen
        if area > img_area * 0.20:
            peri = cv2.arcLength(largest, True)
            approx = cv2.approxPolyDP(largest, 0.02 * peri, True)

            if len(approx) == 4:
                pts = approx.reshape(4, 2).astype(np.float32)
                pts = _order_points(pts)
                warped = _four_point_transform(gray, pts)
                corrected = warped
                logger.info("Corrección de perspectiva aplicada correctamente.")
            else:
                logger.info("Contorno detectado no es cuadrilátero — omitiendo corrección de perspectiva.")

    # 4. Kernel de nitidez
    kernel_sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    sharpened = cv2.filter2D(corrected, -1, kernel_sharpen)

    # Codificar como PNG
    success, buffer = cv2.imencode(".png", sharpened)
    if not success:
        raise RuntimeError("Error al codificar la imagen procesada como PNG.")

    return buffer.tobytes()


def _order_points(pts: np.ndarray) -> np.ndarray:
    """Ordena 4 puntos en el orden: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]   # top-left
    rect[2] = pts[np.argmax(s)]   # bottom-right
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # top-right
    rect[3] = pts[np.argmax(diff)]  # bottom-left
    return rect


def _four_point_transform(image: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Aplica transformación de perspectiva a cuatro puntos."""
    (tl, tr, br, bl) = pts
    width_a = np.linalg.norm(br - bl)
    width_b = np.linalg.norm(tr - tl)
    max_width = max(int(width_a), int(width_b))

    height_a = np.linalg.norm(tr - br)
    height_b = np.linalg.norm(tl - bl)
    max_height = max(int(height_a), int(height_b))

    dst = np.array(
        [[0, 0], [max_width - 1, 0], [max_width - 1, max_height - 1], [0, max_height - 1]],
        dtype=np.float32,
    )
    M = cv2.getPerspectiveTransform(pts, dst)
    return cv2.warpPerspective(image, M, (max_width, max_height))
