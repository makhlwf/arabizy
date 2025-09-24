# enToArKeymap NVDA global plugin for converting English keyboard layout text to Arabic layout.
# Author: makhlwf
# License: GPLv2
# Heads up: I got a little AI help with some tricky parts of this code.
# Everything else is clean and should work perfectly.
# Just sharing in case anyone's curious!

import globalPluginHandler
import scriptHandler
import addonHandler
import globalVars
import api
import textInfos
import ui
import keyboardHandler
import time

# Initialize translation support for NVDA add-on
_curAddon = addonHandler.getCodeAddon()
addonName = _curAddon.name.lower()
_addonSummary = _curAddon.manifest['summary']
addonHandler.initTranslation()

# English → Arabic keymap
EN_TO_AR_MAP = {
    # Top row
    'q': 'ض', 'w': 'ص', 'e': 'ث', 'r': 'ق', 't': 'ف', 'y': 'غ', 'u': 'ع', 'i': 'ه', 'o': 'خ', 'p': 'ح', '[': 'ج', ']': 'د',
    # Home row
    'a': 'ش', 's': 'س', 'd': 'ي', 'f': 'ب', 'g': 'ل', 'h': 'ا', 'j': 'ت', 'k': 'ن', 'l': 'م', ';': 'ك', "'": 'ط',
    # Bottom row
    'z': 'ئ', 'x': 'ء', 'c': 'ؤ', 'v': 'ر', 'b': 'لا', 'n': 'ى', 'm': 'ة', ',': 'و', '.': 'ز', '/': 'ظ',

    # Uppercase equivalents
    'Q': 'ض', 'W': 'ص', 'E': 'ث', 'R': 'ق', 'T': 'ف', 'Y': 'غ', 'U': 'ع', 'I': 'ه', 'O': 'خ', 'P': 'ح', '{': 'ج', '}': 'د',
    'A': 'ش', 'S': 'س', 'D': 'ي', 'F': 'ب', 'G': 'ل', 'H': 'ا', 'J': 'ت', 'K': 'ن', 'L': 'م', ':': 'ك', '"': 'ط',
    'Z': 'ئ', 'X': 'ء', 'C': 'ؤ', 'V': 'ر', 'B': 'لا', 'N': 'ى', 'M': 'ة', '<': 'و', '>': 'ز', '?': 'ظ'
}


def translate_text(text: str) -> str:
    """Convert English-layout text to Arabic-layout text using mapping."""
    return ''.join(EN_TO_AR_MAP.get(char, char) for char in text)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    # Makes this plugin’s scripts visible in NVDA Input Gestures dialog
    scriptCategory = _addonSummary

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if globalVars.appArgs.secure:
            return

    # -------------------
    # Helpers to get text
    # -------------------
    def getSelectedText(self):
        obj = api.getCaretObject()
        try:
            info = obj.makeTextInfo(textInfos.POSITION_SELECTION)
            if info and not info.isCollapsed:
                return info.text
        except Exception:
            pass
        return None

    def getEditableText(self):
        obj = api.getCaretObject()
        try:
            info = obj.makeTextInfo(textInfos.POSITION_ALL)
            if info and info.text:
                return info.text
        except Exception:
            pass
        return None

    def getClipboardText(self):
        try:
            return api.getClipData()
        except Exception:
            return None

    def getTextSmart(self):
        """Try selection → edit box → clipboard (fallback)."""
        return self.getSelectedText() or self.getEditableText() or self.getClipboardText()

    # -------------------
    # Main script
    # -------------------
    @scriptHandler.script(
        description=_("Convert selected or available text from English keyboard layout to Arabic."),
    )
    def script_convertText(self, gesture):
        text = self.getTextSmart()
        if not text:
            ui.message(_("No text available to convert"))
            return

        translated = translate_text(text)
        if not translated:
            ui.message(_("فشل التحويل يا صديق"))
            return

        # Replace selection if possible
        replaced = False
        try:
            obj = api.getCaretObject()
            info = obj.makeTextInfo(textInfos.POSITION_SELECTION)
            if info and not info.isCollapsed:
                info.setText(translated)
                replaced = True
        except Exception:
            pass

        if not replaced:
            # Clipboard fallback: copy translated text and paste
            try:
                api.copyToClip(translated)
                paste_gesture = keyboardHandler.KeyboardInputGesture.fromName("control+v")
                paste_gesture.send()
                time.sleep(0.1)
                replaced = True
            except Exception:
                pass

        if replaced:
            ui.message(_("تم تحويل النص بنجاح والحمد لله"))
        else:
            # As last fallback, just copy to clipboard
            api.copyToClip(translated)
            ui.message(_("Converted text copied to clipboard"))

    # Gesture bindings
    __gestures = {
        "kb:NVDA+shift+a": "convertText",
    }
