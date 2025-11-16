# ✈️ Juego de Avión con Gestos (Hand Gesture Plane Game)

Un simple juego de esquivar obstáculos controlado por la cámara web del usuario. El avión se controla moviendo el dedo índice, detectado en tiempo real usando OpenCV y MediaPipe.

![Imagen de ejemplo del juego](https://i.imgur.com/TuwLqE1.png)
*(Puedes reemplazar esta imagen de enlace si subes tu propia captura)*

## 🚀 Cómo Jugar

1.  Asegúrate de tener una cámara web conectada.
2.  Ejecuta el script.
3.  Mueve tu **dedo índice** hacia arriba y hacia abajo frente a la cámara.
4.  El avión seguirá tu dedo. ¡Esquiva los edificios!
5.  Presiona `ESC` para salir.

## 🛠️ Instalación y Ejecución

Este proyecto fue construido con **Python 3.11**.

1.  Clona este repositorio:
    ```bash
    git clone [https://github.com/fernanzp/plane-gesture-game.git](https://github.com/fernanzp/plane-gesture-game.git)
    ```

2.  Navega a la carpeta del proyecto e instala las dependencias:
    ```bash
    pip install opencv-python mediapipe pygame
    ```

3.  Asegúrate de tener tus imágenes (`avion.png`, `edificio_obstaculo.png`) en una carpeta llamada `assets`.

4.  Ejecuta el juego:
    ```bash
    python hand_game.py
    ```