import unittest
from unittest.mock import Mock

import led_blink


class LedBlinkTests(unittest.TestCase):
    def test_blinks_with_requested_timing_and_cleans_up(self):
        gpio = Mock()
        stopping = Mock()
        stopping.is_set.side_effect = [False, True]
        stopping.wait.side_effect = [False, True]

        led_blink.blink(gpio, stopping)

        gpio.setmode.assert_called_once_with(gpio.BCM)
        gpio.setup.assert_called_once_with(
            led_blink.LED_PIN, gpio.OUT, initial=gpio.LOW
        )
        self.assertEqual(
            gpio.output.call_args_list,
            [
                unittest.mock.call(led_blink.LED_PIN, gpio.HIGH),
                unittest.mock.call(led_blink.LED_PIN, gpio.LOW),
                unittest.mock.call(led_blink.LED_PIN, gpio.LOW),
            ],
        )
        self.assertEqual(
            stopping.wait.call_args_list,
            [
                unittest.mock.call(led_blink.ON_SECONDS),
                unittest.mock.call(led_blink.OFF_SECONDS),
            ],
        )
        gpio.cleanup.assert_called_once_with(led_blink.LED_PIN)

    def test_cleans_up_after_gpio_error(self):
        gpio = Mock()
        gpio.output.side_effect = RuntimeError("GPIO failure")
        stopping = Mock()
        stopping.is_set.return_value = False

        with self.assertRaisesRegex(RuntimeError, "GPIO failure"):
            led_blink.blink(gpio, stopping)

        gpio.cleanup.assert_called_once_with(led_blink.LED_PIN)


if __name__ == "__main__":
    unittest.main()
