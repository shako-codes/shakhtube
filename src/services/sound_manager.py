from PySide6.QtCore import QObject, QUrl
from PySide6.QtMultimedia import QSoundEffect

from src.services.runtime_paths import get_sound_path


class SoundManager(QObject):

    def __init__(self, settings, parent=None):
        super().__init__(parent)

        self.settings = settings
        self.effects = {}
        self.pending_sounds = set()

        self.load_sounds()

    def load_sounds(self):

        sounds = {
            "download_start": "download-start.wav",
            "download_complete": "download-complete.wav",
            "link_detected": "link-detected.wav"
        }

        for name, filename in sounds.items():

            path = get_sound_path(filename)

            if not path.exists():

                print(
                    f"Sound file missing: {path}"
                )

                continue

            effect = QSoundEffect(self)

            effect.setSource(
                QUrl.fromLocalFile(str(path))
            )

            effect.setVolume(0.5)

            effect.loadedChanged.connect(
                lambda sound_name=name, sound_effect=effect:
                    self.play_pending(sound_name, sound_effect)
            )

            effect.statusChanged.connect(
                lambda sound_name=name, sound_effect=effect, sound_path=path:
                    self.handle_status_change(
                        sound_name,
                        sound_effect,
                        sound_path
                    )
            )

            self.effects[name] = effect

    def play_pending(self, sound_name, effect):

        if sound_name not in self.pending_sounds:
            return

        if effect.isLoaded():
            self.pending_sounds.discard(sound_name)
            effect.play()

    def handle_status_change(self, sound_name, effect, path):

        if effect.status() == QSoundEffect.Status.Error:
            self.pending_sounds.discard(sound_name)
            print(
                f"Unable to load sound '{sound_name}': {path}"
            )
            return

        self.play_pending(sound_name, effect)

    def play(self, sound_name):

        if not self.settings.sounds_enabled:
            return

        effect = self.effects.get(sound_name)

        if effect is None:
            print(
                f"Sound not found: {sound_name}"
            )
            return

        if effect.isLoaded():
            effect.play()
        elif effect.status() == QSoundEffect.Status.Error:
            return
        else:
            self.pending_sounds.add(sound_name)

    def set_volume(self, volume):

        volume = max(0.0, min(1.0, volume))

        for effect in self.effects.values():
            effect.setVolume(volume)