import pygame
import sys
import webbrowser
from pathlib import Path
from datetime import datetime

pygame.init()
pygame.mixer.init()

WIDHT, HEIGHT = 900, 560
TITLE = "Launcher Feria ISB 2025 - Mi carrera ideal"
FPS = 60
BG_COLOR = (18,18,24)

# Contador global (se incrementa cuando el usuario abre "ver más")
COUNTER = 0

CLICK_SOUND = None
if Path("assets/click.wav").exists():
    CLICK_SOUND = pygame.mixer.Sound("assets/click.wav")

screen = pygame.display.set_mode((WIDHT, HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("Montserrat", 26)
FONT_SMALL = pygame.font.SysFont("Montserrat", 20)
FONT_BIG = pygame.font.SysFont("Montserrat", 40, bold=True)

# Mensaje temporal tras captura (duración en segundos)
screenshot_msg = ""
screenshot_msg_timer = 0.0
SCREENSHOT_MSG_DURATION = 1.5

def play_click():
    if CLICK_SOUND:
        CLICK_SOUND.play()

def draw_text(surf, text, font, color, center):
    img = font.render(text, True, color)
    rect = img.get_rect(center=center)
    surf.blit(img, rect)

def load_image(path, size=None, fallback_color=(60,60,80)):
    """Carga una imagen si existe. Si no, devuelve un surface color."""
    if Path(path).exists():
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img

    surf = pygame.Surface(size if size else (160,160), pygame.SRCALPHA)
    surf.fill(fallback_color)
    pygame.draw.rect(surf, (100,100,140), surf.get_rect(), border_radius=16)
    return surf

UNIVERSIDADES = [
    {
        "nombre": "UNAM",
        "area": "Ingeniería Civil",
        "URL": "https://www.ingenieria.unam.mx/programas_academicos/licenciatura/civil.php",
        "IMG": "assets/unam.png",
        "RESUMEN": "Capacitado para planear, construir, administrar, conservar, reparar y desmantelar obras civiles aplicando conocimientos científicos y tecnológicos."
    },
    {
        "nombre": "IPN",
        "area": "Ingeniería Civil",
        "URL": "https://www.ipn.mx/oferta-educativa/educacion-superior/ver-carrera.html?id=8&lg=es&nombre=Ingenier%C3%ADa-Civil",
        "IMG": "assets/ipn.png",
        "RESUMEN": "El IPN ofrece formación sólida en ingeniería civil con prácticas e investigación aplicada."
    },
    {
        "nombre": "UAM",
        "area": "Ingeniería Civil",
        "URL": "https://unibetas.com/ingenieria-civil-uaemex/",
        "IMG": "assets/uam.png",
        "RESUMEN": "La carrera de Ingeniería Civil de la UAEMex cuenta con acreditación internacional por el organismo correspondiente."
    },
]

for u in UNIVERSIDADES:
    u["IMG_SURF"] = load_image(u["IMG"], size=(160,160))

class Button:
    def __init__(self, text, x, y, w, h, on_click, *, bg=(45,45,60), fg=(240,240,250), bg_hover=(70,70,100)):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.on_click = on_click
        self.bg = bg
        self.fg = fg
        self.bg_hover = bg_hover
        self.hover = False

    def draw(self, surf):
        color = self.bg_hover if self.hover else self.bg
        pygame.draw.rect(surf, color, self.rect, border_radius=12)
        pygame.draw.rect(surf, (90,90,130), self.rect, width=2, border_radius=12)
        draw_text(surf, self.text, FONT, self.fg, self.rect.center)

    def handle(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                play_click()
                self.on_click()

class Scene:
    def handle(self, event): ...
    def update(self, dt): ...
    def draw(self, surf): ...

class Splash(Scene):
    def __init__(self, next_scene_callback):
        self.time = 0
        self.duration = 1.8
        self.next_scene_callback = next_scene_callback
        self.logo = load_image("assets/isb.png", size=(220,220), fallback_color=(30,30,50))

    def update(self, dt):
        self.time += dt
        if self.time >= self.duration:
            self.next_scene_callback(Menu())

    def draw(self, surf):
        surf.fill(BG_COLOR)
        draw_text(surf, "Feria ISB 2025", FONT_BIG, (230,230,245), (WIDHT//2, 70))
        alpha = min(255, int(255 * self.time / self.duration))
        logo = self.logo.copy()
        logo.set_alpha(alpha)
        surf.blit(logo, logo.get_rect(center=(WIDHT//2, HEIGHT//2)))
        draw_text(surf, "Cargando launcher...", FONT_SMALL, (190,190,210), (WIDHT//2, HEIGHT - 40))

class Menu(Scene):
    def __init__(self):
        self.buttons = []
        self.tittle_y = 36
        padding_x = 60
        w, h = 240, 60

        self.card_rects = []
        start_x = 60
        for i, u in enumerate(UNIVERSIDADES):
            rect = pygame.Rect(start_x + i * 280, 130, 260, 300)
            self.card_rects.append((rect, u))

        self.buttons.append(Button("Acerca de", padding_x, HEIGHT - 80, w, h,
                                   lambda: set_scene(infoScreen(
                                       title="Acerca del launcher",
                                       body=("Este launcher es una base en pygame.\n"
                                             "Selecciona una universidad para ver detalles\n"
                                             "y abre su sitio oficial."),
                                       url=None
                                   ))))
        self.buttons.append(Button("Salir", WIDHT - padding_x - w, HEIGHT - 80, w, h,
                                   lambda: sys.exit(0)))

    def handle(self, event):
        # manejar botones
        for b in self.buttons:
            b.handle(event)

        # manejar clic en tarjetas: al abrir detalle incrementamos el contador
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, u in self.card_rects:
                if rect.collidepoint(event.pos):
                    global COUNTER
                    COUNTER += 1  # <-- contador incrementa cada vez que el usuario "ve más"
                    play_click()
                    set_scene(Detail(u))
                    break

    def update(self, dt): ...

    def draw(self, surf):
        surf.fill(BG_COLOR)
        draw_text(surf, "Selecciona una universidad", FONT_BIG, (235,235,245), (WIDHT//2, 42))

        for rect, u in self.card_rects:
            pygame.draw.rect(surf, (34,34,46), rect, border_radius=16)
            pygame.draw.rect(surf, (90,90,130), rect, width=2, border_radius=16)

            # Mostrar logo centrado arriba del texto (si existe)
            if u.get("IMG_SURF"):
                img_rect = u["IMG_SURF"].get_rect(center=(rect.centerx, rect.y + 90))
                surf.blit(u["IMG_SURF"], img_rect)

            draw_text(surf, u["nombre"], FONT, (240,240,250), (rect.centerx, rect.y + 195))
            draw_text(surf, u["area"], FONT_SMALL, (200,200,220), (rect.centerx, rect.y + 230))

            btn = pygame.Rect(rect.centerx - 80, rect.y + 260, 160, 44)
            mouse_over = btn.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(surf, (70,70,110) if mouse_over else (50,50,85), btn, border_radius=10)
            draw_text(surf, "Ver más", FONT_SMALL, (240,240,250), btn.center)

        for b in self.buttons:
            b.draw(surf)

class Detail(Scene):
    def __init__(self, data):
        self.data = data
        self.img = data["IMG_SURF"]
        self.btn_back = Button("Volver", 40, HEIGHT - 80, 200, 56, lambda: set_scene(Menu()))
        self.btn_open = Button("Abrir sitio web", WIDHT - 280, HEIGHT - 80, 240, 56, self.open_site)

    def open_site(self):
        play_click()
        webbrowser.open(self.data["URL"], new=2)

    def handle(self, event):
        self.btn_back.handle(event)
        self.btn_open.handle(event)

    def update(self, dt): ...

    def draw(self, surf):
        surf.fill(BG_COLOR)
        draw_text(surf, f"{self.data['nombre']} - {self.data['area']}", FONT_BIG, (235,235,245), (WIDHT//2, 42))

        card = pygame.Rect(60, 90, WIDHT-120, 360)
        pygame.draw.rect(surf, (34,34,46), card, border_radius=16)
        pygame.draw.rect(surf, (90,90,130), card, width=2, border_radius=16)

        img_rect = self.img.get_rect(center=(card.x + 140, card.centery))
        surf.blit(self.img, img_rect)

        body = (f"Resumen: {self.data['RESUMEN']}\n\n"
                f"Sitio web: {self.data['URL']}\n"
                "Tip: investiga becas, requisitos y campo laboral.\n"
                "Tarea: agrega esta info a tu Google Sites en la sección Feria ISB.")
        draw_multiline_text(surf, body, FONT_SMALL, (220,220,235), (img_rect.right + 30, card.y + 30), max_width=WIDHT - 120 - 220 - 160)

        self.btn_back.draw(surf)
        self.btn_open.draw(surf)

class infoScreen(Scene):
    def __init__(self, title, body, url=None):
        self.title = title
        self.body = body
        self.url = url
        self.btn_back = Button("Volver", 40, HEIGHT - 80, 200, 56, lambda: set_scene(Menu()))
        if url:
            self.btn_open = Button("Abrir sitio web", WIDHT - 260, HEIGHT - 80, 220, 56, lambda: webbrowser.open(url, new=2))
        else:
            self.btn_open = None

    def handle(self, event):
        self.btn_back.handle(event)
        if self.btn_open:
            self.btn_open.handle(event)

    def draw(self, surf):
        surf.fill(BG_COLOR)
        draw_text(surf, self.title, FONT_BIG, (235,235,245), (WIDHT//2, 42))
        draw_multiline_text(surf, self.body, FONT_SMALL, (220,220,235), (70, 110), max_width=WIDHT - 140)
        self.btn_back.draw(surf)
        if self.btn_open:
            self.btn_open.draw(surf)

def draw_multiline_text(surf, text, font, color, topleft, max_width):
    x, y = topleft
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for w in words:
            test = line + w + " "
            if font.size(test)[0] <= max_width:
                line = test
            else:
                img = font.render(line, True, color)
                surf.blit(img, (x, y))
                y += font.get_linesize() + 2
                line = w + " "
        if line:
            img = font.render(line, True, color)
            surf.blit(img, (x, y))
            y += font.get_linesize() + 8

def draw_hud(surf, dt):
    """Dibuja elementos HUD (contador y mensajes temporales)."""
    # contador en la esquina superior derecha
    draw_text(surf, f"Puntos: {COUNTER}", FONT_SMALL, (235,235,245), (WIDHT - 90, 30))

    # mensaje temporal de captura
    global screenshot_msg_timer, screenshot_msg
    if screenshot_msg:
        screenshot_msg_timer -= dt
        if screenshot_msg_timer > 0:
            # mostrar mensaje centrado arriba a la derecha
            img = FONT_SMALL.render(screenshot_msg, True, (200,200,220))
            rect = img.get_rect(topright=(WIDHT - 10, 60))
            surf.blit(img, rect)
        else:
            screenshot_msg = ""
            screenshot_msg_timer = 0.0

current_scene = None
def set_scene(scene):
    global current_scene
    current_scene = scene

def take_screenshot():
    """Guarda una captura de pantalla en assets/screenshots/ con marca de tiempo."""
    # crear carpeta si no existe
    save_dir = Path("assets/screenshots")
    save_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = save_dir / f"screenshot_{timestamp}.png"
    # guardar la superficie de pantalla actual
    pygame.image.save(screen, str(filename))
    print(f"Captura guardada: {filename}")
    # reproducir sonido opcional
    play_click()
    # mensaje temporal para el HUD
    global screenshot_msg, screenshot_msg_timer
    screenshot_msg = f"Captura guardada: {filename.name}"
    screenshot_msg_timer = SCREENSHOT_MSG_DURATION

def main():
    set_scene(Splash(next_scene_callback=set_scene))
    global screenshot_msg, screenshot_msg_timer
    while True:
        dt = clock.tick(FPS) / 1000  # segundos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            # tecla F12 para captura
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F12:
                take_screenshot()
            if current_scene:
                current_scene.handle(event)
        if current_scene:
            current_scene.update(dt)
            current_scene.draw(screen)

        # dibujar HUD por encima de la escena
        draw_hud(screen, dt)

        pygame.display.flip()

if __name__ == "__main__":
    main()
