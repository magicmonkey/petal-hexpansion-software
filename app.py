import sys
import os
import asyncio
import time

from app import App
from app_components import Menu, clear_background, Notification
from events.input import Buttons, BUTTON_TYPES
from system.hexpansion.config import HexpansionConfig
from system.eventbus import eventbus
from system.hexpansion.events import HexpansionRemovalEvent, HexpansionInsertionEvent
from events.custom import CustomEvent
from system.hexpansion.app import HexpansionManagerApp
from system.capabilities.utils import get_running_apps_by_capability
from system.launcher.utils import APP_DIR

from .led import Petals
from .config import PetalConfig
from . import animations

def _discover_animations():
    # Hard-code these.  It used to auto-discover, but the filesystem
    # is _soooo_ slow that it made it look like the app wasn't starting
    print(dir(animations))
    discovered = [
        ("Simple", animations.anim1),
        ("Wheel", animations.anim2),
        ("Dual wheel", animations.anim3),
        ("Confetti", animations.confetti),
        ("Rainbows", animations.rainbow),
        ("Twinkle", animations.twinkle),
    ]
    return discovered

class PetalApp(App):
    def __init__(self):
        eventbus.on_async(
            CustomEvent,
            self.handle_custom_event,
            self)
        eventbus.on(
            HexpansionInsertionEvent,
            self.handle_hexpansion_insertion,
            self)
        eventbus.on(
            HexpansionRemovalEvent,
            self.handle_hexpansion_removal,
            self)
        self.button_states = Buttons(self)

        self.petals = Petals()
        self.scan_for_petals()

        self.notification = None

        self.animations = _discover_animations()
        self.current_anim_task = None
        self.petal_config = PetalConfig()
        self.start_default_animation()

        self.menu = None
        self.make_menu()

        super().__init__()

    def make_menu(self):
        if self.menu != None:
            self.menu._cleanup()

        menu_items = [name for name, _ in self.animations]
        menu_items.append(f"Auto-run? {self.petal_config.config['run_on_startup']}")

        self.menu = Menu(
            self,
            menu_items,
            select_handler=self.select_handler,
            back_handler=self.back_handler,
        )

    def start_default_animation(self):
        self.run_animation(self.petal_config.config['animation'])

    def select_handler(self, item, position):
        if position == len(self.animations):
            self.petal_config.save_autorun(not self.petal_config.config['run_on_startup'])
            self.update_autorun()
            self.make_menu()
        else:
            self.run_animation(position)

    def run_animation(self, position):
        if self.current_anim_task is not None:
            self.current_anim_task.cancel()
        self.petals.all_led_off()
        _, module = self.animations[position]
        self.petal_config.save_default_animation(position)
        self.current_anim_task = asyncio.create_task(module.anim(self.petals))

    def back_handler(self):
        self.minimise()

    def scan_for_petals(self):
        for i, pin in enumerate(HexpansionManagerApp.hexpansion_pins):
            if not pin.value():
                self.petals.set_petal(HexpansionConfig(i+1), i)
            else:
                self.petals.remove_petal(i)

    def handle_hexpansion_insertion(self, event):
        self.scan_for_petals()

    def handle_hexpansion_removal(self, event):
        self.scan_for_petals()

    def update(self, delta):
        self.menu.update(delta)

    def draw(self, ctx):
        clear_background(ctx)
        self.menu.draw(ctx)
        if self.notification:
            self.notification.draw(ctx)

    async def handle_custom_event(self, evt):

        print("Petals: got a custom event, running alert animation")
        if self.current_anim_task is not None:
            self.current_anim_task.cancel()
    
        self.petals.all_led_off()
        await animations.alert.anim(self.petals)
        self.start_default_animation()

    def update_autorun(self):
        if self.petal_config.config['run_on_startup']:
            with open("/autoexec.bat", "w") as file:
                file.write("Petals")
        else:
            try:
                os.remove("/autoexec.bat")
            except OSError:
                pass  # already absent

__app_export__ = PetalApp
