from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
import threading
import json
import urllib.request

Window.clearcolor = (0.025, 0.035, 0.085, 1)


class Robot(Widget):
    """Mascotte ZEUS dessinée et animée directement dans Kivy."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.phase = 0
        self.bind(pos=self.draw_robot, size=self.draw_robot)
        Clock.schedule_interval(self.animate, 1 / 30)

    def animate(self, dt):
        self.phase += dt * 2.2
        self.draw_robot()

    def draw_robot(self, *_):
        self.canvas.clear()

        w, h = self.size
        if w <= 0 or h <= 0:
            return

        cx = self.x + w / 2
        cy = self.y + h / 2 + dp(5) + dp(7) * __import__("math").sin(self.phase)

        head_w = min(w * 0.57, dp(180))
        head_h = min(h * 0.64, dp(125))
        x = cx - head_w / 2
        y = cy - head_h / 2

        with self.canvas:
            # Halo lumineux derrière le robot
            Color(0.08, 0.55, 1, 0.10)
            Ellipse(pos=(cx - head_w * 0.85, cy - head_h * 0.85),
                   size=(head_w * 1.7, head_h * 1.7))

            Color(0.15, 0.65, 1, 0.35)
            Line(circle=(cx, cy, head_w * 0.67), width=1.3)

            # Antenne
            Color(0.25, 0.75, 1, 1)
            Line(points=[cx, y + head_h, cx, y + head_h + dp(22)],
                 width=dp(2))
            Color(0.25, 0.9, 1, 1)
            Ellipse(pos=(cx - dp(6), y + head_h + dp(17)),
                    size=(dp(12), dp(12)))

            # Oreilles
            Color(0.18, 0.36, 0.65, 1)
            RoundedRectangle(pos=(x - dp(13), cy - dp(18)),
                             size=(dp(20), dp(38)), radius=[dp(8)])
            RoundedRectangle(pos=(x + head_w - dp(7), cy - dp(18)),
                             size=(dp(20), dp(38)), radius=[dp(8)])

            # Corps de la tête
            Color(0.22, 0.36, 0.59, 1)
            RoundedRectangle(pos=(x, y), size=(head_w, head_h),
                             radius=[dp(30)])

            Color(0.48, 0.72, 0.95, 1)
            Line(rounded_rectangle=(x, y, head_w, head_h, dp(30)),
                 width=dp(2))

            # Visage sombre
            Color(0.025, 0.075, 0.16, 1)
            RoundedRectangle(
                pos=(x + dp(12), y + dp(16)),
                size=(head_w - dp(24), head_h - dp(32)),
                radius=[dp(23)]
            )

            # Yeux lumineux
            eye_y = cy + dp(5)
            eye_dx = head_w * 0.22
            for ex in (cx - eye_dx, cx + eye_dx):
                Color(0.0, 0.65, 1, 0.22)
                Ellipse(pos=(ex - dp(17), eye_y - dp(17)),
                        size=(dp(34), dp(34)))
                Color(0.25, 0.92, 1, 1)
                Ellipse(pos=(ex - dp(8), eye_y - dp(9)),
                        size=(dp(16), dp(19)))
                Color(1, 1, 1, 0.9)
                Ellipse(pos=(ex - dp(4), eye_y + dp(2)),
                        size=(dp(5), dp(5)))

            # Sourire
            Color(0.15, 0.85, 1, 1)
            Line(points=[
                cx - dp(13), cy - dp(21),
                cx - dp(6), cy - dp(25),
                cx + dp(6), cy - dp(25),
                cx + dp(13), cy - dp(21)
            ], width=dp(2))

            # Petite lumière sur le front
            Color(0.35, 0.8, 1, 0.8)
            Ellipse(pos=(cx - dp(3), y + head_h - dp(13)),
                    size=(dp(6), dp(6)))


class Message(Label):
    def __init__(self, user=False, **kwargs):
        super().__init__(**kwargs)
        self.user = user
        self.size_hint_y = None
        self.halign = "left"
        self.valign = "middle"
        self.padding = (dp(15), dp(12))
        self.color = (0.92, 0.96, 1, 1)
        self.font_size = "15sp"
        self.bind(texture_size=self.update_height, width=self.update_text)
        with self.canvas.before:
            if user:
                Color(0.16, 0.30, 0.58, 1)
            else:
                Color(0.075, 0.13, 0.25, 1)
            self.bg = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(17)]
            )
        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_text(self, *_):
        self.text_size = (max(0, self.width - dp(30)), None)

    def update_height(self, *_):
        self.height = self.texture_size[1] + dp(25)

    def update_bg(self, *_):
        self.bg.pos = self.pos
        self.bg.size = self.size


class ZeusApp(App):
    def build(self):
        self.title = "ZEUS"
        Window.softinput_mode = "resize"

        root = BoxLayout(
            orientation="vertical",
            padding=[dp(18), dp(12), dp(18), dp(12)],
            spacing=dp(8)
        )

        # En-tête
        header = BoxLayout(
            size_hint_y=None, height=dp(52), spacing=dp(10)
        )

        brand = BoxLayout(orientation="vertical", spacing=0)
        brand.add_widget(Label(
            text="[b]ZEUS[/b]",
            markup=True,
            font_size="25sp",
            color=(0.55, 0.78, 1, 1),
            halign="left",
            valign="middle"
        ))
        brand.add_widget(Label(
            text="INTELLIGENCE ARTIFICIELLE LOCALE",
            font_size="9sp",
            color=(0.48, 0.63, 0.8, 1),
            halign="left"
        ))

        status = Label(
            text="[color=55e6c1]●[/color] [color=ccd9f2]PRÊT[/color]",
            markup=True,
            font_size="12sp",
            size_hint_x=None,
            width=dp(85)
        )

        header.add_widget(brand)
        header.add_widget(status)
        root.add_widget(header)

        # Zone d'accueil avec mascotte
        hero = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(230),
            spacing=dp(0)
        )

        self.robot = Robot(size_hint=(1, 1))
        hero.add_widget(self.robot)

        hero.add_widget(Label(
            text="[b]Bonjour, je suis ZEUS[/b]",
            markup=True,
            font_size="20sp",
            color=(0.86, 0.93, 1, 1),
            size_hint_y=None,
            height=dp(30)
        ))
        hero.add_widget(Label(
            text="Ton compagnon intelligent est à ton écoute.",
            font_size="12sp",
            color=(0.55, 0.67, 0.82, 1),
            size_hint_y=None,
            height=dp(24)
        ))
        root.add_widget(hero)

        # Conversation
        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10),
            padding=[dp(2), dp(8)]
        )
        self.chat.bind(minimum_height=self.chat.setter("height"))

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(3),
            scroll_type=["bars", "content"]
        )
        scroll.add_widget(self.chat)
        root.add_widget(scroll)

        self.add_message(
            "ZEUS",
            "Je suis prêt à discuter avec toi. Que souhaites-tu faire ?",
            False
        )

        # Barre de saisie
        footer = BoxLayout(
            size_hint_y=None,
            height=dp(58),
            spacing=dp(9)
        )

        self.entry = TextInput(
            hint_text="Écris à ZEUS...",
            multiline=False,
            font_size="16sp",
            foreground_color=(0.95, 0.97, 1, 1),
            hint_text_color=(0.48, 0.58, 0.72, 1),
            background_normal="",
            background_active="",
            background_color=(0.075, 0.12, 0.22, 1),
            cursor_color=(0.3, 0.85, 1, 1),
            padding=[dp(15), dp(17), dp(12), dp(10)]
        )
        self.entry.bind(on_text_validate=self.send_message)

        send = Button(
            text="➤",
            size_hint_x=None,
            width=dp(60),
            font_size="25sp",
            background_normal="",
            background_down="",
            background_color=(0.12, 0.48, 0.85, 1),
            color=(1, 1, 1, 1)
        )
        send.bind(on_release=self.send_message)

        footer.add_widget(self.entry)
        footer.add_widget(send)
        root.add_widget(footer)

        return root

    def add_message(self, sender, content, user):
        message = Message(
            user=user,
            text=f"[b]{sender}[/b]\n{content}",
            markup=True,
            size_hint_x=1
        )
        self.chat.add_widget(message)

        if hasattr(self, "chat"):
            Clock.schedule_once(
                lambda dt: self.scroll_to_bottom(), 0.1
            )

    def scroll_to_bottom(self):
        if self.chat.parent:
            self.chat.parent.scroll_y = 0

    def ask_zeus(self, text):
        try:
            data = json.dumps({
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Tu es ZEUS, un assistant sympathique, "
                            "intelligent et bienveillant. "
                            "Réponds toujours en français."
                        )
                    },
                    {"role": "user", "content": text}
                ],
                "temperature": 0.7,
                "max_tokens": 250
            }).encode()

            req = urllib.request.Request(
                "http://127.0.0.1:8080/v1/chat/completions",
                data=data,
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(req, timeout=180) as response:
                result = json.loads(response.read())

            answer = (
                result["choices"][0]["message"].get("content")
                or "Je n'ai pas réussi à formuler une réponse."
            )

            Clock.schedule_once(
                lambda dt: self.add_message("ZEUS", answer, False)
            )

        except Exception as e:
            Clock.schedule_once(
                lambda dt, error=str(e): self.add_message(
                    "ZEUS", "Connexion impossible : " + error, False
                )
            )

    def send_message(self, *_):
        text = self.entry.text.strip()
        if not text:
            return

        self.add_message("TOI", text, True)
        self.entry.text = ""

        threading.Thread(
            target=self.ask_zeus,
            args=(text,),
            daemon=True
        ).start()


if __name__ == "__main__":
    ZeusApp().run()
