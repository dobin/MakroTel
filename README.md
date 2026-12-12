# MakroTel

MakroTel is a Python application and UI framework inspired by the French Minitel, the videotex terminal network used for online services before the modern web. It recreates that text-based experience with: 
* page-and-component interface
* optimized redraws
* simple animations designed for a slow connection. 
It can connect to a Minitel terminal or run locally for development.

The app includes:
* RSS news readers
* e-zine reader
* weather

Its components can also be used to build other Minitel-style interfaces and BBS applications.

> MakroTel is a slow, Minitel-inspired information space—part BBS, part dashboard, part small interactive environment. It pairs a distinctive text-based interface with carefully chosen reading and news, creating a calmer alternative to the speed and noise of modern feeds.

## Install

Use Python 3 and install the dependencies from the repository root:

```powershell
python -m pip install -r requirements.txt
```

For local curses mode on Windows, install `windows-curses` as well:

```powershell
python -m pip install windows-curses
```

## Usage

- **Linux local tester:** run `python makrotel-linux.py` in a terminal. This uses curses to test the application locally without a Minitel device.
- **Minitel terminal:** connect the terminal (or compatible serial adapter) and run `python makrotel.py`. The default serial device is `/dev/ttyUSB0`; pass another device path as the first argument, for example `python makrotel.py /dev/ttyUSB1`.

The overview page lists the available features. Use the displayed keys to open a page; RSS readers require network access. The application redraws only changed screen cells to reduce traffic over the Minitel connection.





