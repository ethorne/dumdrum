#!/usr/bin/env python3
"""
Listens for MIDI notes, and playes a corresponding sound.
Intended to be used on a PiSound.

USAGE

dumdrum.py [--list-ports|--listen]

FLAGS

--list-ports    see what ports are available
--listen        listen to incoming midi (but don't play nothing)
"""

import argparse

from dumdrum.dumJack import DumJack


def parse_args():
    parser = argparse.ArgumentParser(
            description="trigger samples from MIDI input like a dum lil drummer")
    parser.add_argument("--listen",
                        action="store_true",
                        help="print incoming note numbers instead of playing")
    parser.add_argument("--list-ports",
                        action="store_true",
                        help="list JACK MIDI/audio ports and exit")
    return parser.parse_args()

def main():
    jack = DumJack()
    args = parse_args()

    if args.list_ports:
        jack.list_ports()
        jack.close()
        return

    jack.run(listen_only=args.listen)


if __name__ == "__main__":
    main()

