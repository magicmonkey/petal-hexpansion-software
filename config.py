import settings

CONFIG_KEY = "petals"

DEFAULT_CONFIG = {
    "animation": 0,
    "run_on_startup": False,
}

def load_config():
    config = settings.get(CONFIG_KEY)
    if config is None:
        return DEFAULT_CONFIG.copy()
    merged = DEFAULT_CONFIG.copy()
    merged.update(config)
    return merged

def save_config(config):
    settings.set(CONFIG_KEY, config)
    settings.save()

class PetalConfig:
    def __init__(self):
        self.config = load_config()

    def save_default_animation(self, anim):
        self.config['animation'] = anim
        save_config(self.config)

    def save_autorun(self, autorun):
        self.config['run_on_startup'] = autorun
        save_config(self.config)

