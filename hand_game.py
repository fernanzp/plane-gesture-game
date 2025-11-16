import cv2
import mediapipe as mp
import pygame
import random
import time
import numpy as np 
import os 

# --- Pygame Setup ---
pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Hand Gesture Plane Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 55)

# --- Colors ---
COLOR_BACKGROUND = (0, 0, 50)  # Dark Blue
# COLOR_OBSTACLE = (255, 0, 0)  # Ya no usamos un color para dibujar los obstáculos
COLOR_TEXT = (255, 255, 255) # White

# --- MediaPipe Hand Setup ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# --- OpenCV Webcam Setup ---
cap = cv2.VideoCapture(0)
cam_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
cam_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# --- Configuración de la cámara en Pygame ---
CAM_DISPLAY_WIDTH = 240  
CAM_DISPLAY_HEIGHT = int(CAM_DISPLAY_WIDTH * (cam_h / cam_w)) 
CAM_POS_X = 10  
CAM_POS_Y = 10 

# --- Game Variables ---
player_width = 84.5 
player_height = 42 
player_collision_rect = pygame.Rect(100, SCREEN_HEIGHT // 2 - player_height // 2, player_width, player_height) 

obstacles = []
obstacle_speed = 7
spawn_rate = 50  
obstacle_timer = 0
score = 0
game_over = False

# --- Carga de la imagen del avión ---
assets_path = os.path.join(os.path.dirname(__file__), 'assets') 
player_image_path = os.path.join(assets_path, 'avion.png') 

try:
    player_image = pygame.image.load(player_image_path).convert_alpha() 
    player_image = pygame.transform.scale(player_image, (player_width, player_height))
except pygame.error as e:
    print(f"Error al cargar la imagen del avión: {e}")
    print(f"Asegúrate de que 'avion.png' esté en la carpeta 'assets' y la ruta sea correcta: {player_image_path}")
    player_image = None

# --- NUEVO: Carga de la imagen del obstáculo ---
obstacle_image_path = os.path.join(assets_path, 'edificio_obstaculo.png')

try:
    # Carga la imagen del edificio, sin escalar aún
    building_base_image = pygame.image.load(obstacle_image_path).convert_alpha()
    # La imagen del edificio tiene un ancho fijo para todos los obstáculos
    # Su altura se estirará dependiendo de 'obs_height'
    # Vamos a usar el 'obs_width' del obstáculo como el ancho del edificio
    BUILDING_IMAGE_WIDTH = 100 # MODIFICADO: Esto define el ancho de tu edificio

except pygame.error as e:
    print(f"Error al cargar la imagen del edificio: {e}")
    print(f"Asegúrate de que 'edificio_obstaculo.png' esté en la carpeta 'assets' y la ruta sea correcta: {obstacle_image_path}")
    building_base_image = None # Si falla, usamos el fallback del rectángulo


# --- Helper Function to Draw Text ---
def draw_text(text, x, y):
    img = font.render(text, True, COLOR_TEXT)
    screen.blit(img, (x, y))

# --- Main Game Loop ---
running = True
while running:

    # --- 1. Pygame Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif game_over:
                game_over = False
                obstacles = []
                score = 0
                player_collision_rect.centery = SCREEN_HEIGHT // 2 

    # --- 2. OpenCV & MediaPipe Hand Tracking ---
    success, image = cap.read()
    if not success:
        continue

    image = cv2.flip(image, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    # --- 3. The "Bridge": Control Game with Hand ---
    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0] 
        index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
        finger_y = int(index_tip.y * SCREEN_HEIGHT)

        if not game_over:
            player_collision_rect.centery = finger_y

        if player_collision_rect.top < 0: player_collision_rect.top = 0
        if player_collision_rect.bottom > SCREEN_HEIGHT: player_collision_rect.bottom = SCREEN_HEIGHT
            
        mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # --- 4. Game Logic (Update State) ---
    if not game_over:
        obstacle_timer += 1
        if obstacle_timer > spawn_rate:
            obstacle_timer = 0
            obs_height = random.randint(100, 300)
            # --- MODIFICADO: Usamos el ancho fijo para la imagen del edificio ---
            obs_width = BUILDING_IMAGE_WIDTH 
            
            if random.choice([True, False]):
                new_obstacle = pygame.Rect(SCREEN_WIDTH, 0, obs_width, obs_height)
            else:
                new_obstacle = pygame.Rect(SCREEN_WIDTH, SCREEN_HEIGHT - obs_height, obs_width, obs_height)
            obstacles.append(new_obstacle)

        for obs in obstacles[:]:
            obs.x -= obstacle_speed
            if obs.right < 0:
                obstacles.remove(obs)
                score += 1 

        for obs in obstacles:
            if player_collision_rect.colliderect(obs):
                game_over = True

    # --- 5. Drawing (Render) ---
    screen.fill(COLOR_BACKGROUND) 

    if game_over:
        draw_text("GAME OVER", SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 - 50)
        draw_text(f"Score: {score}", SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2)
        draw_text("Press any key to restart", SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 + 50)
    else:
        # Dibuja el avión
        if player_image: 
            screen.blit(player_image, player_collision_rect)
        else: 
            pygame.draw.rect(screen, (255, 255, 0), player_collision_rect) 

        # --- MODIFICADO: Dibuja los obstáculos usando la imagen ---
        # --- MODIFICADO: Dibuja los obstáculos usando la imagen ---
        for obs in obstacles:
            if building_base_image: # Si la imagen del edificio se cargó correctamente
                # 1. Escala la imagen base del edificio a la altura actual del obstáculo
                scaled_building_image = pygame.transform.scale(
                    building_base_image, (obs.width, obs.height)
                )

                # 2. NUEVO: Comprueba si es un obstáculo de arriba y voltéalo
                if obs.top == 0:
                    scaled_building_image = pygame.transform.flip(
                        scaled_building_image, False, True # (superficie, flip_x, flip_y)
                    )
                
                # 3. Dibuja la imagen (volteada o no)
                screen.blit(scaled_building_image, obs)
            
            else: # Fallback: dibuja un rectángulo rojo si la imagen no carga
                pygame.draw.rect(screen, (255, 0, 0), obs) # Rojo

        score_x_pos = SCREEN_WIDTH - 200 
        draw_text(f"Score: {score}", score_x_pos, 10)

    # --- Dibujar la cámara en la pantalla de Pygame ---
    try:
        image_rgb_display = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        cam_surface = pygame.image.frombuffer(
            image_rgb_display.tobytes(), (cam_w, cam_h), "RGB"
        )
        cam_surface_small = pygame.transform.scale(
            cam_surface, (CAM_DISPLAY_WIDTH, CAM_DISPLAY_HEIGHT)
        )
        
        screen.blit(cam_surface_small, (CAM_POS_X, CAM_POS_Y))
        
        pygame.draw.rect(screen, COLOR_TEXT, 
                         (CAM_POS_X - 2, CAM_POS_Y - 2, 
                          CAM_DISPLAY_WIDTH + 4, CAM_DISPLAY_HEIGHT + 4), 2)
        
    except Exception as e:
        print(f"Error al dibujar la cámara: {e}")

    pygame.display.flip()
    
    clock.tick(30)

# --- 6. Cleanup ---
cap.release()
pygame.quit()