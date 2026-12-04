# DAC validation — D
Use S2 as a stock regression reference, not as port verification.

| Case | Stock observation | Port acceptance |
|---|---|---|
| unplugged/ordinary headphone, toggle | h2w 0/2; hifi_mode 0/10/11; property OFF/OFF/ON | real route and low safe gain; property alone insufficient |
| 44.1k/16 input DAC OFF/ON | 48k/16 mixer and ALSA both | reproduce stable 48k first; native 44.1 is separate improvement |
| 48k input | no dedicated stock playback case | verify wired normal playback and physical route |
| 96/192k PCM24 DAC ON | DIRECT, HAL writes; readable PCM closed | verify framework/HAL rate/format/route, actual transport/codec clocks separately |
| 96/192 DAC OFF | NOT_EXERCISED | safe fallback/rejection; no stock capability claim |
| screen OFF 96k | short DIRECT activity, audio suspend blocker | long unplugged playback, resume, power and interruption regression |
| Advanced/AUX/impedance | NOT_EXERCISED | only safe loads with calibrated equipment and separately authorized tests |
| DoP / bit-perfect / analog | NOT_EXERCISED | independent transport and measurement evidence; no assumption from file format |

No S device collection repeats. A/B provide offline KDZ/DTB/driver evidence first. T alone may perform later approved tests after boot/recovery review. Use low level synthetic audio, measured load, initial low media volume, no forced high gain. Capture before/after jack and DAC state, AudioFlinger/AudioPolicy active output, PCM or compress parameters, codec/backend and clocks when allowed; distinguish unavailable from closed. For actual analog path compare signal at headphone output with appropriate instrument; bit-perfect requires sample-level verification and no unintended resampling/effects/volume changes. AudioFlinger direct is not a bit-perfect claim.

Host verification:
```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic -I audio/anna tests/audio/route_policy_test.c -o /tmp/anna-route-policy
/tmp/anna-route-policy
python3 -m unittest discover -s tests/audio -v
python3 tools/audio/port.py --lge <pinned-lge> --qcom <pinned-caf>
```
CI host compilation and source anchor verification do not compile the Android HAL or sepolicy. Use tools/audio/diagnose.py with local hw_params captures and source-rate/request/jack; it refuses to infer physical rate or bit-perfect.

Port test gates: initial route/mute order, low gain normal toggle while idle, toggle refusal during media/capture, fresh open, last close, reconnect, HAL/service death, failed path/parameter, multi-stream/refcounts, speaker/notification/call/BT/USB transition, actual jack detach (including simultaneous writes), packed direct start/stop/detach, suspend/resume and power. For all cases record artifact hash, exact model/build, route/clock evidence and error log. No port test has been exercised; all hardware success claims remain blocked.
