import time

import pygame
try:  # moviepy >= 2.0 dropped the moviepy.editor namespace
    from moviepy import VideoFileClip
except ImportError:  # pragma: no cover - moviepy 1.x fallback
    from moviepy.editor import VideoFileClip

from game_objects.level_1.projectiles import DeathStarProjectile
from settings import *
from ..spaceship import Spaceship


def play_clip(video_path):
    """Play a cutscene, ignoring any playback failure.

    ``preview`` needs a working backend (pygame on moviepy 1.x, ffplay on 2.x).
    A missing codec or headless environment must not take the whole game down,
    so any error here is swallowed and the game simply skips the cutscene.
    """
    try:
        clip = VideoFileClip(video_path)
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Could not load cutscene {video_path}: {exc}")
        return
    try:
        try:
            clip.preview(fullscreen=True)
        except TypeError:  # moviepy 2.x preview() has no fullscreen argument
            clip.preview()
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Could not play cutscene {video_path}: {exc}")
    finally:
        clip.close()


class DeathStar(Spaceship):
    def __init__(self, position, energy):
        super().__init__(position, 0, DEATHSTAR_SPRITE, DEATHSTAR_SOUND)
        self.energy = energy
        self.projectiles = []
        self.hasShoot = False
        self.hasHit = False
        self.last_second = time.time()

    def draw(self, screen):
        screen.blit(self.rotated, self.rect)

        if 0 < self.energy < 30 and not self.hasShoot:
            pygame.draw.circle(screen, (0, 255, 0), (self.rect.centerx + 100, self.rect.centery - 120),
                               self.energy)
        elif self.energy >= 30 and not self.hasShoot:
            self.hasShoot = True
            self.projectiles.append(DeathStarProjectile((self.rect.centerx, self.rect.centery)))
            self.play_video()
            pygame.mixer.Sound(self.sound_path).play()
        elif self.hasShoot and not self.hasHit:
            pygame.draw.circle(screen, (0, 255, 0), (self.rect.centerx + 100, self.rect.centery - 120), 30)
            for projectile in self.projectiles:
                projectile.draw(screen)

    def update(self):
        for projectile in self.projectiles:
            projectile.update()
            if projectile.y < 0 or projectile.y > HEIGHT or projectile.x < 0 or projectile.x > WIDTH:
                self.projectiles.remove(projectile)
        current_time = time.time()

        # Si ha pasado un segundo reduce la energía
        if current_time - self.last_second >= 1:
            if self.energy > 0:
                self.energy -= 3
            self.last_second = current_time

    def play_video(self):
        play_clip(DEATHSTAR_SHOOT_VIDEO)


class DeathstarSpaceship(Spaceship):
    def __init__(self, position, sprite):
        super().__init__(position, 2, sprite, None)
        self.isDestroyed = False

    def draw(self, screen):
        if not self.isDestroyed:
            self.rotated = pygame.transform.rotate(self.image, self.angle)
            screen.blit(self.rotated, self.rect)
        elif self.animating:
            self.current_sprite_index += 1
            if self.current_sprite_index >= len(self.explosion_sprite):
                self.animating = False
            else:
                # Calculamos la posición de la explosión en base al centro de la nave y el tamaño de la explosión
                explosion_x = self.rect.centerx - self.explosion_sprite[int(self.current_sprite_index)].get_width() / 2
                explosion_y = self.rect.centery - self.explosion_sprite[int(self.current_sprite_index)].get_height() / 2
                # Dibujamos la explosión
                screen.blit(self.explosion_sprite[int(self.current_sprite_index)], (explosion_x, explosion_y))


class FinalDeathstar(DeathStar):
    def __init__(self, position):
        super().__init__(position, 0)

    def play_video(self):
        play_clip(DEATHSTAR_HIT_EARTH_VIDEO)

    def update(self):
        current_time = time.time()

        # Si ha pasado un segundo reduce la energía
        if current_time - self.last_second >= 1:
            if self.energy > 0:
                self.energy -= 3
            self.last_second = current_time

    def draw(self, screen):
        screen.blit(self.rotated, self.rect)

        if 0 < self.energy < 30 and not self.hasShoot:
            pygame.draw.circle(screen, (0, 255, 0), (self.rect.centerx + 100, self.rect.centery - 120),
                               self.energy)
        elif self.energy >= 30 and not self.hasShoot:
            self.play_video()
            self.hasShoot = True
