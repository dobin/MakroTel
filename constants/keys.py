#!/usr/bin/env python
# -*- coding: utf-8 -*-

import enum


"""Unified key constants for all terminal types

This module provides a unified interface for key constants across different
terminal types (Minitel and Curses). Components should import keys from here
instead of directly from terminal-specific modules.
"""

from config import PROG_MODE

# Minitel colors actually (monochrome crt)
class MINITEL_COLOR(enum.Enum):
    BLACK = 0
    GREY_1 = 4
    GREY_2 = 1
    GREY_3 = 5
    GREY_4 = 2
    GREY_5 = 6
    GREY_6 = 3
    WHITE = 7


class MINITEL_SIZE(enum.Enum):
    NORMAL = 0
    DOUBLE_WIDTH = 1
    DOUBLE_HEIGHT = 2
    DOUBLE_SIZE = 3


if PROG_MODE == "minitel":
    from terminals.minitel_constants import (
        UP, DOWN, LEFT, RIGHT, 
        RETURN, ENTER, 
        BS, DC3, FUNC_PRE,
        SEND, CANCEL, GUIDE, SUMMARY, CORRECTION, NEXT,
        SHIFT_UP, SHIFT_DOWN, SHIFT_LEFT, SHIFT_RIGHT,
        CTRL_LEFT, REPEAT, ESC
    )
    
    # Map minitel constants to unified names
    KEY_UP = UP
    KEY_DOWN = DOWN 
    KEY_LEFT = LEFT
    KEY_RIGHT = RIGHT
    KEY_ENTER = 10  # Canonical enter; ENTER (0x0D) and ENVOI are translated to it
    KEY_BACKSPACE = BS
    KEY_CORRECTION = CORRECTION

    LINE_VERTICAL_LEFT = "\x7B"
    LINE_VERTICAL_CENTER = "\x7C"
    LINE_VERTICAL_RIGHT = "\x7D"

    LINE_HORIZONTAL_TOP = "\x7E"
    LINE_HORIZONTAL_CENTER = "\x60"
    LINE_HORIZONTAL_BOTTOM = "\x5F"

    CTRL_1 = SEND        # envoyer (send)
    CTRL_2 = RETURN        # retourner (return)
    CTRL_3 = REPEAT        # répéter (repeat)
    CTRL_4 = GUIDE        # guide (guide)
    CTRL_5 = CANCEL        # annuler (cancel)
    CTRL_6 = SUMMARY        # résumé / sommaire (summary)
    CTRL_7 = CORRECTION        # correction (correction)
    CTRL_8 = NEXT        # suivant / suite (next)

    CTRL_ASCII_1 = [ ESC, FUNC_PRE, 0x4D ]
    CTRL_ASCII_2 = [ ESC, FUNC_PRE, 0x52 ]
    CTRL_ASCII_3 = [ ESC, FUNC_PRE, 0x53 ]
    CTRL_ASCII_4 = [ ESC, FUNC_PRE, 0x6D ]
    CTRL_ASCII_5 = [ ESC, FUNC_PRE, 0x51 ]
    CTRL_ASCII_6 = [ ESC, FUNC_PRE, 0x50 ]
    CTRL_ASCII_7 = [ ESC, FUNC_PRE, 0x6C ]
    CTRL_ASCII_8 = [ ESC, FUNC_PRE, 0x6E ]

    # Raw terminal key -> canonical key (applied by the terminal on input)
    KEY_ALIASES = [(ENTER, KEY_ENTER), (SEND, KEY_ENTER)]


    #CTRL_1 = [ ESC, 0x4f, 0x4d]        # envoyer (send)
    #CTRL_2 = [ ESC, 0x4f, 0x52]        # retourner (return)
    #CTRL_3 = [ ESC, 0x4f, 0x53]        # répéter (repeat)
    #CTRL_4 = [ ESC, 0x4f, 0x6d]        # guide (guide)
    #CTRL_5 = [ ESC, 0x4f, 0x51]        # annuler (cancel)
    #CTRL_6 = [ ESC, 0x4f, 0x50]        # résumé / sommaire (summary)
    #CTRL_7 = [ ESC, 0x4f, 0x6c]        # correction (correction)
    #CTRL_8 = [ ESC, 0x4f, 0x6e]        # suivant / suite (next)


else:
    import curses
    
    # Map curses constants to unified names
    KEY_UP = curses.KEY_UP
    KEY_DOWN = curses.KEY_DOWN
    KEY_LEFT = curses.KEY_LEFT
    KEY_RIGHT = curses.KEY_RIGHT
    KEY_ENTER = 10  # Canonical enter; 13 is translated to it
    KEY_BACKSPACE = curses.KEY_BACKSPACE
    KEY_CORRECTION = curses.KEY_BACKSPACE

    CTRL_1 = curses.KEY_F1
    CTRL_2 = curses.KEY_F2
    CTRL_3 = curses.KEY_F3
    CTRL_4 = curses.KEY_F4
    CTRL_5 = curses.KEY_F5
    CTRL_6 = curses.KEY_F6
    CTRL_7 = curses.KEY_F7
    CTRL_8 = curses.KEY_F8
    CTRL_ESC = 27  # ASCII code for ESC key (curses doesn't have KEY_ESC)

    LINE_HORIZONTAL_TOP = '-'
    LINE_HORIZONTAL_CENTER = '-'
    LINE_HORIZONTAL_BOTTOM = '_'

    LINE_VERTICAL_LEFT = '|'
    LINE_VERTICAL_CENTER = '|'
    LINE_VERTICAL_RIGHT = '|'

    CTRL_ASCII_1 = ''
    CTRL_ASCII_2 = 'b'
    CTRL_ASCII_3 = ''
    CTRL_ASCII_4 = 'o'
    CTRL_ASCII_5 = ''
    CTRL_ASCII_6 = ''
    CTRL_ASCII_7 = ''
    CTRL_ASCII_8 = ''

    # Raw terminal key -> canonical key (applied by the terminal on input)
    KEY_ALIASES = [(13, KEY_ENTER), (curses.KEY_ENTER, KEY_ENTER)]


# Export all unified key constants
__all__ = [
    'KEY_UP', 'KEY_DOWN', 'KEY_LEFT', 'KEY_RIGHT',
    'KEY_ENTER', 'KEY_BACKSPACE', 'KEY_CORRECTION',
    'KEY_ALIASES', 'normalize_key',
]


def normalize_key(keys):
    """Translate a raw terminal key Sequence into its canonical key."""
    from components.sequence import Sequence
    if keys is None:
        return None
    for raw, canonical in KEY_ALIASES:
        if keys.egale(raw):
            return Sequence(canonical)
    return keys
