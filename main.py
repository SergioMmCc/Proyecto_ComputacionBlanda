from kivy.app import App
from kivy.uix.screenmanager import ScreenManager

from screens import GameScreen, EnergyScreen


class PuzzleHopfieldApp(App):
    def build(self):
        self.title = '8-Puzzle Hopfield – Computación Blanda'
        sm = ScreenManager()
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(EnergyScreen(name='energy'))
        return sm


if __name__ == '__main__':
    PuzzleHopfieldApp().run()