# MakroTel

MakroTel is a Python application and UI framework inspired by the French Minitel, the videotex terminal network used for online services before the modern web. It recreates that text-based experience with: 
* page-and-component interface
* optimized redraws
* simple animations designed for a slow connection. 
* dynamic 40 and 80 character wide screen support

It can connect to a Minitel terminal or run locally for development.

The app includes:
* RSS news readers
* e-zine reader
* weather

Its components can also be used to build other Minitel-style interfaces and BBS applications.

> MakroTel is a slow, Minitel-inspired information space—part BBS, part dashboard, part small interactive environment. It pairs a distinctive text-based interface with carefully chosen reading and news, creating a calmer alternative to the speed and noise of modern feeds.

## Install

Use Linux and Python 3 and install the dependencies from the repository root:

```sh
python -m pip install -r requirements.txt
```

For local curses mode on Windows, install `windows-curses` as well:

```sh
python -m pip install windows-curses
```

## Usage

The overview page lists the available features. Use the displayed keys to open a page; RSS readers require network access. 

### Linux

run
```sh
python makrotel-linux.py`
```

in a terminal. This uses curses to test the application locally without a Minitel device.


### Minitel terminal

connect the terminal (or compatible serial adapter) and run
```sh
python makrotel.py`
```

The default serial device is `/dev/ttyUSB0`; pass another device path as the first argument, for example `python makrotel.py /dev/ttyUSB1`.

Tested with Minitel 1B RTIC 9 NFZ 330 via RS323 UART USB to DIN 5 cable.  

