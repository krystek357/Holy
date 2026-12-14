import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import os
import sys
import tkinter as tk
from PIL import Image, ImageTk
import comtypes
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

try:
    import pygame
    MA_PYGAME = True
except ImportError:
    MA_PYGAME = False

try:
    import keyboard
    MA_KEYBOARD = True
except ImportError:
    MA_KEYBOARD = False


def pobierz_sciezke(nazwa_pliku):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, nazwa_pliku)
    return os.path.join(os.path.abspath("."), nazwa_pliku)


def ustaw_glosnosc_na_max():
    try:
        comtypes.CoInitialize()
        devices = AudioUtilities.GetSpeakers()
        if hasattr(devices, "EndpointVolume"):
            volume = devices.EndpointVolume
        else:
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = interface.QueryInterface(IAudioEndpointVolume)
        volume.SetMute(0, None)
        volume.SetMasterVolumeLevelScalar(1.0, None)
    except Exception:
        pass


def mci_komenda(komenda):
    bufor = ctypes.create_unicode_buffer(255)
    ctypes.windll.winmm.mciSendStringW(komenda, bufor, 254, 0)
    return bufor.value


def wlacz_dzwiek(sciezka_audio):
    if MA_PYGAME:
        try:
            pygame.mixer.pre_init(44100, -16, 2, 2048)
            pygame.mixer.init()
            pygame.mixer.music.load(sciezka_audio)
            pygame.mixer.music.set_volume(1.0)
            pygame.mixer.music.play(-1)
            return
        except Exception:
            pass

    try:
        mci_komenda("close dzwiek_prank")
        mci_komenda(f'open "{sciezka_audio}" type mpegvideo alias dzwiek_prank')
        mci_komenda("setaudio dzwiek_prank volume to 1000")
        mci_komenda("play dzwiek_prank from 0")
    except Exception:
        pass


def pilnuj_petli_dzwieku():
    if MA_PYGAME:
        try:
            if pygame.mixer.get_init() and not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)
            return
        except Exception:
            pass

    try:
        status = mci_komenda("status dzwiek_prank mode")
        if status == "stopped":
            mci_komenda("play dzwiek_prank from 0")
    except Exception:
        pass


def zablokuj_klawisze():
    if not MA_KEYBOARD:
        return
    klawisze = [
        "esc", "alt", "tab", "f4", "win", "left windows", "right windows",
        "ctrl", "left ctrl", "right ctrl", "shift", "delete", "backspace",
        "volume up", "volume down", "volume mute"
    ]
    for k in klawisze:
        try:
            keyboard.block_key(k)
        except Exception:
            pass


def wymus_pozycje_okna(root, szerokosc, wysokosc):
    try:
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if not hwnd:
            hwnd = root.winfo_id()
        # HWND_TOPMOST = -1, SWP_SHOWWINDOW = 0x0040
        ctypes.windll.user32.SetWindowPos(hwnd, -1, 0, 0, szerokosc, wysokosc, 0x0040)
    except Exception:
        pass


def pokaz_obrazek_pelny_ekran(sciezka_obrazka):
    root = tk.Tk()

    szerokosc_ekranu = ctypes.windll.user32.GetSystemMetrics(0)
    wysokosc_ekranu = ctypes.windll.user32.GetSystemMetrics(1)

    root.overrideredirect(True)
    root.geometry(f"{szerokosc_ekranu}x{wysokosc_ekranu}+0+0")
    root.attributes("-topmost", True)
    root.configure(background="black", bd=0, highlightthickness=0)
    root.config(cursor="none")

    obraz = Image.open(sciezka_obrazka).convert("RGB")
    obraz = obraz.resize((szerokosc_ekranu, wysokosc_ekranu), Image.Resampling.LANCZOS)
    zdjecie_tk = ImageTk.PhotoImage(obraz)

    plotno = tk.Canvas(
        root,
        width=szerokosc_ekranu,
        height=wysokosc_ekranu,
        bg="black",
        bd=0,
        highlightthickness=0
    )
    plotno.place(x=0, y=0, width=szerokosc_ekranu, height=wysokosc_ekranu)
    plotno.create_image(0, 0, anchor="nw", image=zdjecie_tk)
    plotno.image = zdjecie_tk

    root.update_idletasks()
    wymus_pozycje_okna(root, szerokosc_ekranu, wysokosc_ekranu)

    root.protocol("WM_DELETE_WINDOW", lambda: None)

    def utrzymuj_blokade():
        root.attributes("-topmost", True)
        wymus_pozycje_okna(root, szerokosc_ekranu, wysokosc_ekranu)
        root.lift()
        root.focus_force()
        try:
            root.grab_set_global()
        except Exception:
            pass
        ustaw_glosnosc_na_max()
        pilnuj_petli_dzwieku()
        root.after(150, utrzymuj_blokade)

    root.bind("<FocusOut>", lambda e: utrzymuj_blokade())
    utrzymuj_blokade()
    root.mainloop()


if __name__ == "__main__":
    sciezka_png = pobierz_sciezke("obrazek.png")
    sciezka_mp3 = pobierz_sciezke("dzwiek.mp3")

    zablokuj_klawisze()
    ustaw_glosnosc_na_max()
    wlacz_dzwiek(sciezka_mp3)
    pokaz_obrazek_pelny_ekran(sciezka_png)
