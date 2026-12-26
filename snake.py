import random
import time
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.config import Config
from kivy.metrics import dp
from kivy.uix.widget import Widget

Config.set("graphics", "resizable", False)
Config.set("input", "mouse", "mouse,multitouch_on_demand")

import kivy.graphics as graphs
import kivy.properties as props
from kivy.core.window import Window
from pygame import mixer

mixer.init()
eat = mixer.Sound("sounds/eat.mp3")
death = mixer.Sound("sounds/death.mp3")
mixer.music.load("sounds/intro_music.mp3")
mixer.music.play(-1)
mixer.music.set_volume(0.8)

screen_width = 1200
screen_height = 800


def correct_screen_size(num):
    leftover = num % 40
    if num % 40 == 0:
        if num // 40 % 2 == 0:
            return num - 40
        else:
            return num
    else:
        if (num - leftover) // 40 % 2 == 0:
            return num - leftover - 40
        else:
            return num - leftover


working_width = correct_screen_size(screen_width)
working_height = correct_screen_size(screen_height) - 80


class MainCanvas(Widget):
    score_shown1 = props.StringProperty(str(0))
    score_shown2 = props.StringProperty(str(0))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.w, self.h = working_width, working_height
        Window.size = (working_width, working_height)
        Window.top = 60
        Window.left = (screen_width - working_width) / 2
        self._keyboard = Window.request_keyboard(self._keyboard_closed, self)
        self._keyboard.bind(on_key_down=self._on_keyboard_down)

        self.sq_size = dp(40)

        self.match_score1 = 0
        self.match_score2 = 0

        self.coords1 = [
            [dp(self.w / 2) + 3.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
            [dp(self.w / 2) + 4.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
            [dp(self.w / 2) + 5.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
        ]

        self.coords2 = [
            [
                dp(self.w / 2) - 3.5 * self.sq_size - self.sq_size,
                self.h / 2 - self.sq_size / 2,
            ],
            [
                dp(self.w / 2) - 4.5 * self.sq_size - self.sq_size,
                self.h / 2 - self.sq_size / 2,
            ],
            [
                dp(self.w / 2) - 5.5 * self.sq_size - self.sq_size,
                self.h / 2 - self.sq_size / 2,
            ],
        ]

        self.parts1 = []
        self.parts2 = []

        self.color = "No"
        self.first = True
        self.state1 = "left"
        self.state2 = "right"
        self.eaten = True
        self.eaten2 = True

        self.score1 = 0
        self.pre_score = 0
        self.streak1 = 1

        self.score2 = 0
        self.pre_score2 = 0
        self.streak2 = 1

        self.score_a = 0
        self.score_b = 0
        self.apple_x, self.apple_y = 0, 0
        self.game_state = True
        self.lock1 = False
        self.lock2 = False
        self.move_b = True
        self.crash1 = False
        self.crash2 = False
        self.got1 = False
        self.got2 = False
        self.inc1 = 0
        self.inc2 = 0
        self.wait = 0.3
        self.clr1 = (255, 250, 250)
        self.clr2 = (255, 250, 250)
        self.stopped = True

        self.lbl1_len = 1
        self.lbl2_len = 1

        self.bind(on_touch_down=self.start)

    def start(self, instance, touch):
        self.ids.score_label1.color = (0, 1, 0, 1)
        self.ids.score_label2.color = (1, 1, 0, 1)

        if type(touch) == str:
            go = True
        else:
            if touch.button == "left":
                go = True
            else:
                go = False
        if self.stopped and go:
            self.draw_snake()
            self.canvas.children = self.canvas.children[:9]
            mixer.music.unload()
            mixer.music.load("sounds/game_music.mp3")
            mixer.music.play(-1)
            self.game_halt()
        return instance, touch

    # chat gpt
    def game_halt(self):
        if self.first:
            self.coords1 = [
                [dp(self.w / 2) + 3.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
                [dp(self.w / 2) + 4.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
                [dp(self.w / 2) + 5.5 * self.sq_size, self.h / 2 - self.sq_size / 2],
            ]

            self.coords2 = [
                [
                    dp(self.w / 2) - 3.5 * self.sq_size - self.sq_size,
                    self.h / 2 - self.sq_size / 2,
                ],
                [
                    dp(self.w / 2) - 4.5 * self.sq_size - self.sq_size,
                    self.h / 2 - self.sq_size / 2,
                ],
                [
                    dp(self.w / 2) - 5.5 * self.sq_size - self.sq_size,
                    self.h / 2 - self.sq_size / 2,
                ],
            ]

            self.parts1 = []
            self.parts2 = []

            self.color = "No"
            self.winner = None
            self.first = True
            self.state1 = "left"
            self.state2 = "right"
            self.eaten = True
            self.eaten2 = True

            self.score1 = 0
            self.pre_score = 0
            self.streak1 = 1

            self.score2 = 0
            self.pre_score2 = 0
            self.streak2 = 1

            self.score_a = 0
            self.score_b = 0
            self.apple_x, self.apple_y = 0, 0
            self.game_state = True
            self.lock1 = False
            self.lock2 = False
            self.move_b = True
            self.crash1 = False
            self.crash2 = False
            self.got1 = False
            self.got2 = False
            self.inc1 = 0
            self.inc2 = 0
            self.wait = 0.1
            self.clr1 = (255, 250, 250)
            self.clr2 = (255, 250, 250)
            self.stopped = True

            self.lbl1_len = 1
            self.lbl2_len = 1

            self.draw_snake()
            self.stopped = False
            self.ids.apple.pos = (dp(self.w / 2) - dp(20), dp(self.h / 2) - dp(20))
            self.ids.title_text1.text = ""
            self.ids.title_text2.text = ""
            self.ids.game_over_text.text = ""
            self.ids.winner_text.text = ""
            num = random.randint(0, 1)
            if num == 0:
                Clock.schedule_interval(self.move_snake1, self.wait)
                Clock.schedule_interval(self.move_snake2, self.wait)
            else:
                Clock.schedule_interval(self.move_snake2, self.wait)
                Clock.schedule_interval(self.move_snake1, self.wait)
            Clock.schedule_interval(self.check, 1 / 60)
        else:
            mixer.music.unload()
            mixer.music.load("sounds/intro_music.mp3")
            mixer.music.play(-1)
            if self.score1 > self.score2:
                if self.color == "Green":
                    self.winner = "Green"
                elif self.color == "Yellow":
                    if self.score1 > self.score2 + 10:
                        self.winner = None
                    else:
                        self.winner = "Yellow"
            elif self.score1 < self.score2:
                if self.color == "Yellow":
                    self.winner = "Yellow"
                elif self.color == "Green":
                    if self.score2 > self.score1 + 10:
                        self.winner = None
                    else:
                        self.winner = "Green"
            else:
                self.winner = self.color

            if self.winner == "Yellow":
                self.match_score2 += 1
                show = (1, 1, 0, 1)
            elif self.winner == "Green":
                show = (0, 1, 0, 1)
                self.match_score1 += 1
            else:
                show = (1, 1, 1, 1)

            if self.winner is None:
                text = "No one wins, it's a tie!"
            else:
                text = f"Game over, {self.winner} is the winner!"

            self.ids.game_over_text.text = "Click anywhere to play"
            self.ids.winner_text.text = text
            self.ids.winner_text.color = show

            self.ids.score_label1.text = str(self.match_score1)
            self.ids.score_label2.text = str(self.match_score2)

            self.ids.score_label1.color = (1, 1, 1, 1)
            self.ids.score_label2.color = (1, 1, 1, 1)

            self.first = True
            Clock.unschedule(self.move_snake1)
            Clock.unschedule(self.move_snake2)
            Clock.unschedule(self.check)

    def draw_ellipse(self, color, pos, size):
        color: tuple
        pos: tuple
        size: tuple
        r, g, b, a = color
        with self.canvas:
            graphs.Color(r, g, b, a)
            ellipse = graphs.Ellipse(pos=pos, size=size)

        return ellipse

    def draw_snake(self, color=None):
        if color is None:
            pass
        with self.canvas:
            graphs.Color(0, 1, 0)
            for i in self.coords1:
                self.parts1.append(
                    graphs.Ellipse(pos=(i[0], i[1]), size=(self.sq_size, self.sq_size))
                )
            self.eye1_1 = self.draw_ellipse(
                (0, 0, 0, 1),
                (self.coords1[0][0] + dp(5), self.coords1[0][1] + dp(26)),
                (dp(8), dp(8)),
            )
            self.eye1_2 = self.draw_ellipse(
                (0, 0, 0, 1),
                (self.coords1[0][0] + dp(5), self.coords1[0][1] + dp(8)),
                (dp(8), dp(8)),
            )
            graphs.Color(1, 1, 0)
            for i in self.coords2:
                self.parts2.append(
                    graphs.Ellipse(pos=(i[0], i[1]), size=(self.sq_size, self.sq_size))
                )
            self.eye2_1 = self.draw_ellipse(
                (0, 0, 0, 1),
                (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(26)),
                (dp(8), dp(8)),
            )
            self.eye2_2 = self.draw_ellipse(
                (0, 0, 0, 1),
                (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(8)),
                (dp(8), dp(8)),
            )

    # chat gpt
    def move_snake1(self, dt):
        if self.stopped:
            return

        self.coords1.pop(-1)
        if self.state1 == "left":
            self.coords1.insert(0, [self.coords1[0][0] - dp(40), self.coords1[0][1]])
            self.eye1_1.pos = (self.coords1[0][0] + dp(5), self.coords1[0][1] + dp(26))
            self.eye1_2.pos = (self.coords1[0][0] + dp(5), self.coords1[0][1] + dp(8))
        elif self.state1 == "right":
            self.coords1.insert(0, [self.coords1[0][0] + dp(40), self.coords1[0][1]])
            self.eye1_1.pos = (self.coords1[0][0] + dp(26), self.coords1[0][1] + dp(26))
            self.eye1_2.pos = (self.coords1[0][0] + dp(26), self.coords1[0][1] + dp(8))
        elif self.state1 == "up":
            self.coords1.insert(0, [self.coords1[0][0], self.coords1[0][1] + dp(40)])
            self.eye1_1.pos = (self.coords1[0][0] + dp(8), self.coords1[0][1] + dp(26))
            self.eye1_2.pos = (self.coords1[0][0] + dp(26), self.coords1[0][1] + dp(26))
        elif self.state1 == "down":
            self.coords1.insert(0, [self.coords1[0][0], self.coords1[0][1] - dp(40)])
            self.eye1_1.pos = (self.coords1[0][0] + dp(8), self.coords1[0][1] + dp(5))
            self.eye1_2.pos = (self.coords1[0][0] + dp(26), self.coords1[0][1] + dp(5))

        for i in range(len(self.parts1)):
            self.parts1[i].pos = (self.coords1[i][0], self.coords1[i][1])

        self.lock1 = False

    def move_snake2(self, dt):
        if self.stopped:
            return

        self.coords2.pop(-1)
        if self.state2 == "left":
            self.coords2.insert(0, [self.coords2[0][0] - dp(40), self.coords2[0][1]])
            self.eye2_1.pos = (self.coords2[0][0] + dp(5), self.coords2[0][1] + dp(26))
            self.eye2_2.pos = (self.coords2[0][0] + dp(5), self.coords2[0][1] + dp(8))
        elif self.state2 == "right":
            self.coords2.insert(0, [self.coords2[0][0] + dp(40), self.coords2[0][1]])
            self.eye2_1.pos = (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(26))
            self.eye2_2.pos = (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(8))
        elif self.state2 == "up":
            self.coords2.insert(0, [self.coords2[0][0], self.coords2[0][1] + dp(40)])
            self.eye2_1.pos = (self.coords2[0][0] + dp(8), self.coords2[0][1] + dp(26))
            self.eye2_2.pos = (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(26))
        elif self.state2 == "down":
            self.coords2.insert(0, [self.coords2[0][0], self.coords2[0][1] - dp(40)])
            self.eye2_1.pos = (self.coords2[0][0] + dp(8), self.coords2[0][1] + dp(5))
            self.eye2_2.pos = (self.coords2[0][0] + dp(26), self.coords2[0][1] + dp(5))

        for i in range(len(self.parts2)):
            self.parts2[i].pos = (self.coords2[i][0], self.coords2[i][1])

        self.lock2 = False

    def stop_moves(self):
        self.stopped = True
        props.Clock.unschedule(self.move_snake1)
        props.Clock.unschedule(self.move_snake2)
        props.Clock.unschedule(self.check)
        self.game_halt()

    def check(self, dt):
        # Apples
        adder = len(self.ids.score_label1.text) * 10
        adder2 = len(self.ids.score_label2.text) * 10
        self.ids.score_label1.pos = dp(self.w) - dp(adder + 50), -dp(30)
        self.ids.score_label2.pos = -dp(40) + dp(adder2), -dp(30)
        choice = random.randint(0, 1)
        if self.eaten:
            if not self.first:
                eat.play()

            self.pre_score = self.score1
            self.pre_score2 = self.score2

            self.score_shown1 = str(self.score1)
            self.score_shown2 = str(self.score2)

            self.lbl1_len = len(self.ids.score_label1.text) * 10
            self.lbl2_len = len(self.ids.score_label2.text) * 10

            if self.streak1 > 3 or self.streak2 > 3:
                self.ids.fire_img.size = (dp(30), dp(30))
                if self.streak1 >= 3:
                    self.ids.fire_img.pos = (
                        dp(self.w) - dp(1.5 * self.lbl1_len + 50),
                        dp(5),
                    )
                elif self.streak2 >= 3:
                    self.ids.fire_img.pos = (dp(1.5 * self.lbl2_len + 20), dp(5))
            else:
                self.ids.fire_img.size = (dp(0), dp(0))

            while True:
                if self.first:
                    self.apple_x = self.w / 2 - dp(40) / 2
                    self.apple_y = self.h / 2 - dp(40) / 2
                    break
                else:
                    x = random.randint(0, int(self.w // 40) - 1)
                    y = random.randint(0, int(self.h // 40) - 1)
                    self.apple_x = x * 40
                    self.apple_y = y * 40
                if (
                    not [self.apple_x, self.apple_y] in self.coords1
                    and not [self.apple_x, self.apple_y] in self.coords2
                ):
                    break
            if self.first:
                self.first = False
            else:
                self.ids.apple.pos = (self.apple_x, self.apple_y)

            self.eaten = False

        if [self.apple_x, self.apple_y] == self.coords1[0]:
            self.eaten = True
            self.got1 = True
            if self.streak1 >= 3:
                self.inc1 = self.streak1 - 1
            else:
                self.inc1 = 1

        if [self.apple_x, self.apple_y] == self.coords2[0]:
            self.eaten = True
            self.got2 = True
            if self.streak2 >= 3:
                self.inc2 = self.streak2 - 1
            else:
                self.inc2 = 1
        if self.got1 and self.got2:
            if choice == 1:
                self.coords1.append(self.coords1[-1])
                self.parts1.append(
                    self.draw_ellipse(
                        (0, 1, 0, 1),
                        (self.coords1[-1][0], self.coords1[-1][1]),
                        (self.sq_size, self.sq_size),
                    )
                )
                self.score1 += self.inc1
                self.streak1 += 1
                self.streak2 = 1
                self.wait -= 0.007
            else:
                self.coords2.append(self.coords2[-1])
                self.parts2.append(
                    self.draw_ellipse(
                        (1, 1, 0, 1),
                        (self.coords2[-1][0], self.coords2[-1][1]),
                        (self.sq_size, self.sq_size),
                    )
                )
                self.score2 += self.inc2
                self.streak2 += 1
                self.streak1 = 1
                self.wait -= 0.007
        elif self.got1:
            self.coords1.append(self.coords1[-1])
            self.parts1.append(
                self.draw_ellipse(
                    (0, 1, 0, 1),
                    (self.coords1[-1][0], self.coords1[-1][1]),
                    (self.sq_size, self.sq_size),
                )
            )
            self.score1 += self.inc1
            self.streak1 += 1
            self.streak2 = 1
            self.wait -= 0.007
        elif self.got2:
            self.coords2.append(self.coords2[-1])
            self.parts2.append(
                self.draw_ellipse(
                    (1, 1, 0, 1),
                    (self.coords2[-1][0], self.coords2[-1][1]),
                    (self.sq_size, self.sq_size),
                )
            )
            self.score2 += self.inc2
            self.streak2 += 1
            self.streak1 = 1
            self.wait -= 0.007

        self.got1, self.got2 = False, False

        # Death
        if (
            self.coords1[0][0] < 0
            or self.coords1[0][0] > self.w - 40
            or self.coords1[0][1] < 0
            or self.coords1[0][1] > self.h - 40
        ):
            self.color = "Yellow"
            self.score_a = self.score2
            self.score_b = self.score1
            self.crash1 = True

        if (
            self.coords2[0][0] < 0
            or self.coords2[0][0] > self.w - 40
            or self.coords2[0][1] < 0
            or self.coords2[0][1] > self.h - 40
        ):
            self.color = "Green"
            self.score_a = self.score1
            self.score_b = self.score2
            self.crash2 = True

        if self.coords1[0] in self.coords1[1:]:
            self.color = "Yellow"
            self.score_a = self.score2
            self.score_b = self.score1
            self.crash1 = True

        if self.coords2[0] in self.coords2[1:]:
            self.color = "Green"
            self.score_a = self.score1
            self.score_b = self.score2
            self.crash2 = True

        if self.crash1 or self.crash2:
            death.play()
            self.stop_moves()

        if self.crash1 and self.crash2:
            num = random.randint(0, 1)
            if num == 1:
                self.color = "Green"
                self.score_a = self.score1
                self.score_b = self.score2
            else:
                self.color = "Yellow"
                self.score_a = self.score2
                self.score_b = self.score1
        self.crash1, self.crash2 = False, False

    def _keyboard_closed(self):
        self._keyboard.unbind(on_key_down=self._on_keyboard_down)
        self._keyboard = None

    def _on_keyboard_down(self, keyboard, keycode, text, modifiers):
        if keycode[1] == "spacebar" or keycode[1] == "enter":
            self.start(None, "left")
        if not self.lock1:
            if keycode[1] == "left" and self.state1 != "right":
                self.lock1 = True
                self.state1 = "left"
            elif keycode[1] == "right" and self.state1 != "left":
                self.lock1 = True
                self.state1 = "right"
            elif keycode[1] == "up" and self.state1 != "down":
                self.lock1 = True
                self.state1 = "up"
            elif keycode[1] == "down" and self.state1 != "up":
                self.lock1 = True
                self.state1 = "down"

        if not self.lock2:
            if keycode[1] == "a" and self.state2 != "right":
                self.lock2 = True
                self.state2 = "left"
            elif keycode[1] == "d" and self.state2 != "left":
                self.lock2 = True
                self.state2 = "right"
            elif keycode[1] == "w" and self.state2 != "down":
                self.lock2 = True
                self.state2 = "up"
            elif keycode[1] == "s" and self.state2 != "up":
                self.lock2 = True
                self.state2 = "down"

        return True


class Snake(App):
    def build(self):
        self.title = "Σκώληκες"
        self.icon = "images/worm.png"


if __name__ == "__main__":
    Snake().run()
