[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/afox63375-maker/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/afox63375-maker/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

# Five More Minutes, Forever

The world's worst alarm clock has tried everything: bent bells ringing
themselves hoarse, a megaphone, cymbals and drumsticks, confetti, a
bucket of water, even tickling feathers. The giant orange cat sprawled
across the dawn bedroom has slept through all of it — blissful, cheeks
rosy, dreaming in soft bubbles and a full moon — with one heavy paw
draped over the tiny, sweating clock, snoozing it into surrender. The
sun is up. The cat is not.

The scene is drawn procedurally with a small signed-distance rasterizer
(analytic anti-aliasing, no image libraries) and a hand-rolled PNG
encoder, using only the Python standard library. There is no text,
letter or numeral anywhere in the image; the clock face carries plain
ticks only.

## How to run

```sh
python3 main.py
```

This writes `entry.png` (exactly 1024x1024, under 1 MiB) to the
directory named by `MAKEFUN_OUTPUT_DIR`, or `/output` when that
variable is unset, and prints the byte size. Output is deterministic:
identical bytes on every run.
