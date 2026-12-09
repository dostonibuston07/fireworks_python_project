вimport math
import random
import pygame

# Анимация разноцветных фейерверков с прозрачностью и гравитацией.
pygame.init()

WIDTH, HEIGHT = 960, 540
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Анимация фейерверков")
clock = pygame.time.Clock()

GRAVITY = 0.075
PARTICLES_PER_BURST = 115
particles = []
rockets = []


def random_color():
    """Возвращает случайный яркий цвет."""
    return (
        random.randint(100, 255),
        random.randint(100, 255),
        random.randint(100, 255),
    )


class Particle:
    def __init__(self, x, y, color, angle, speed):
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.alpha = 255
        self.fade = random.uniform(2.0, 4.2)
        self.radius = random.randint(2, 4)

    def update(self):
        self.vx *= 0.985
        self.vy *= 0.985
        self.vy += GRAVITY  # Гравитация тянет частицы вниз
        self.x += self.vx
        self.y += self.vy
        self.alpha = max(0, self.alpha - self.fade)  # Затухание прозрачности

    def draw(self, surface):
        if self.alpha <= 0:
            return

        # Рисуем частицу на отдельной поверхности с альфа-каналом.
        size = self.radius * 4
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            (*self.color, int(self.alpha * 0.22)),
            (size // 2, size // 2),
            self.radius * 2,
        )
        pygame.draw.circle(
            glow,
            (*self.color, int(self.alpha)),
            (size // 2, size // 2),
            self.radius,
        )
        surface.blit(glow, (int(self.x - size / 2), int(self.y - size / 2)))


class Rocket:
    def __init__(self, width, height):
        self.x = random.randint(50, max(51, width - 50))
        self.y = height + 5
        self.target_y = random.randint(int(height * 0.18), int(height * 0.52))
        self.speed = random.uniform(5.0, 7.5)
        self.color = random_color()

    def update(self):
        self.y -= self.speed
        return self.y <= self.target_y

    def draw(self, surface):
        pygame.draw.line(
            surface, self.color,
            (int(self.x), int(self.y)),
            (int(self.x), int(self.y + 12)), 3
        )


def explode(x, y, base_color=None):
    if base_color is None:
        base_color = random_color()

    count = PARTICLES_PER_BURST + random.randint(-20, 25)
    for i in range(count):
        angle = (2 * math.pi * i / count) + random.uniform(-0.08, 0.08)
        speed = random.uniform(1.2, 5.2)
        color = base_color if random.random() < 0.72 else random_color()
        particles.append(Particle(x, y, color, angle, speed))


def main():
    global screen  # Используем глобальное окно и обновляем его при изменении размера
    running = True
    spawn_timer = 0
    width, height = screen.get_size()

    while running:
        dt = clock.tick(60)
        width, height = screen.get_size()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                explode(*event.pos)

        # Лёгкое затемнение вместо полной очистки — остаются следы частиц.
        fade_layer = pygame.Surface((width, height), pygame.SRCALPHA)
        fade_layer.fill((0, 0, 0, 48))
        screen.blit(fade_layer, (0, 0))

        spawn_timer += dt
        if spawn_timer >= 850:
            spawn_timer = 0
            if len(rockets) < 5:
                rockets.append(Rocket(width, height))

        for rocket in rockets[:]:
            if rocket.update():
                explode(rocket.x, rocket.y, rocket.color)
                rockets.remove(rocket)
            else:
                rocket.draw(screen)

        for particle in particles[:]:
            particle.update()
            particle.draw(screen)
            if particle.alpha <= 0 or particle.y > height + 30:
                particles.remove(particle)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    # Начальные фейерверки
    explode(WIDTH * 0.28, HEIGHT * 0.35)
    explode(WIDTH * 0.72, HEIGHT * 0.28)
    main()
