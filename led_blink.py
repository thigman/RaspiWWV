#!/usr/bin/env python3
"""Blink the status LED on BCM GPIO17."""

import signal
import threading

LED_PIN = 17
ON_SECONDS = 0.25
OFF_SECONDS = 0.75


def blink(gpio, stopping):
    gpio.setmode(gpio.BCM)
    gpio.setup(LED_PIN, gpio.OUT, initial=gpio.LOW)
    try:
        while not stopping.is_set():
            gpio.output(LED_PIN, gpio.HIGH)
            if stopping.wait(ON_SECONDS):
                break
            gpio.output(LED_PIN, gpio.LOW)
            stopping.wait(OFF_SECONDS)
    finally:
        try:
            gpio.output(LED_PIN, gpio.LOW)
        finally:
            gpio.cleanup(LED_PIN)


def main():
    import RPi.GPIO as GPIO

    stopping = threading.Event()

    def request_stop(signum, frame):
        stopping.set()

    previous_sigint = signal.signal(signal.SIGINT, request_stop)
    previous_sigterm = signal.signal(signal.SIGTERM, request_stop)
    try:
        print("Blinking LED on BCM GPIO17.", flush=True)
        blink(GPIO, stopping)
    finally:
        signal.signal(signal.SIGINT, previous_sigint)
        signal.signal(signal.SIGTERM, previous_sigterm)


if __name__ == "__main__":
    main()
