from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
import threading
import json
import urllib.request

Window.clearcolor = (0.055, 0.06, 0.12, 1)


class Message(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.text_size = (Window.width - dp(65), None)
        self.halign = "left"
        self.valign = "middle"
        self.padding = (dp(14), dp(12))
        self.bind(texture_size=self.update_height)

    def update_height(self, *_):
        self.height = self.texture_size[1] + dp(24)


class ZeusApp(App):
    def build(self):
        self.title = "ZEUS"

        root = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        # En-tête et mascotte
        header = BoxLayout(size_hint_y=None, height=dp(90), spacing=dp(12))

        robot = Label(
            text="🤖",
            font_size="48sp",
            size_hint_x=None,
            width=dp(75)
        )

        identity = BoxLayout(orientation="vertical", spacing=dp(2))
        identity.add_widget(Label(
            text="[b]ZEUS[/b]",
            markup=True,
            font_size="25sp",
            color=(0.65, 0.75, 1, 1),
            halign="left"
        ))
        identity.add_widget(Label(
            text="Ton compagnon intelligent  •  Local",
            font_size="12sp",
            color=(0.65, 0.68, 0.78, 1),
            halign="left"
        ))

        header.add_widget(robot)
        header.add_widget(identity)
        root.add_widget(header)

        # Zone de conversation
        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(12),
            padding=dp(8)
        )
        self.chat.bind(minimum_height=self.chat.setter("height"))

        scroll = ScrollView()
        scroll.add_widget(self.chat)
        root.add_widget(scroll)

        self.add_message(
            "ZEUS",
            "Salut ! 😊 Je suis ZEUS. Mon cerveau local est prêt. "
            "Nous allons bientôt pouvoir discuter ensemble !",
            False
        )

        # Zone de saisie
        footer = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        self.entry = TextInput(
            hint_text="Écris un message...",
            multiline=False,
            font_size="16sp",
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.62, 0.7, 1),
            background_color=(0.13, 0.15, 0.24, 1),
            cursor_color=(0.6, 0.7, 1, 1),
            padding=dp(14)
        )
        self.entry.bind(on_text_validate=self.send_message)

        send = Button(
            text="➤",
            size_hint_x=None,
            width=dp(58),
            font_size="23sp",
            background_normal="",
            background_color=(0.35, 0.38, 0.85, 1)
        )
        send.bind(on_release=self.send_message)

        footer.add_widget(self.entry)
        footer.add_widget(send)
        root.add_widget(footer)

        return root

    def add_message(self, sender, content, user):
        color = (0.22, 0.25, 0.42, 1) if user else (0.12, 0.15, 0.25, 1)
        message = Message(
            text=f"[b]{sender}[/b]\n{content}",
            markup=True,
            color=(0.94, 0.95, 1, 1),
            font_size="15sp",
            size_hint_x=1
        )
        from kivy.graphics import Color, RoundedRectangle

        with message.canvas.before:
            Color(*color)
            message.bg = RoundedRectangle(
                pos=message.pos,
                size=message.size,
                radius=[dp(14)]
            )

        message.bind(pos=lambda obj, val: setattr(obj.bg, "pos", val))
        message.bind(size=lambda obj, val: setattr(obj.bg, "size", val))
        self.chat.add_widget(message)

    def ask_zeus(self, text):
        try:
            data = json.dumps({
                "messages": [
                    {"role": "system", "content": "Tu es ZEUS, un petit robot sympathique. Réponds toujours en français."},
                    {"role": "user", "content": text}
                ],
                "temperature": 0.7,
                "max_tokens": 200
            }).encode()

            req = urllib.request.Request(
                "http://127.0.0.1:8080/v1/chat/completions",
                data=data,
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(req, timeout=180) as response:
                result = json.loads(response.read())

            message = result["choices"][0]["message"]
            answer = message.get("content") or message.get("reasoning_content") or "Je n'ai pas réussi à formuler une réponse."
            Clock.schedule_once(lambda dt: self.add_message("ZEUS", answer, False))

        except Exception as e:
            Clock.schedule_once(lambda dt: self.add_message("ZEUS", "Erreur : " + str(e), False))

    def send_message(self, *_):
        text = self.entry.text.strip()
        if not text:
            return

        self.add_message("Toi", text, True)
        self.entry.text = ""

        threading.Thread(
            target=self.ask_zeus,
            args=(text,),
            daemon=True
        ).start()


if __name__ == "__main__":
    ZeusApp().run()
