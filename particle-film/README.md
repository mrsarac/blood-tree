# particle-film: "written in code"

A 15 second, 1920x1080, 30 fps particle film written in Blood 0.0.28: no GPU, no samples, no engine. Sixty thousand points; each position is a pure function of (point id, time), so any frame can be rendered alone.

1. 0-4.5 s: a comet writes a trefoil thread (cyan, violet, magenta).
2. 4-9 s: the thread unravels into a slowly turning globe of threads (36 meridians, 18 parallels).
3. 8.5-12.2 s: the globe falls into the words "written / in code" (JetBrains Mono Bold, pixels sampled from a mask).
4. 12.8-15 s: the words break apart into dust and fade to black.

The sound track (`sound.blood`) is synthesized from scratch: pad, pen scratch that follows the comet, riser, glass plucks that speed up, bells, a thump. It is mastered to -14 LUFS with an in-package BS.1770 meter.

## Run

Run from this folder (the font is opened by a relative path).

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build -o out/pf
out/pf frame 250 out/f250.ppm          # one frame
out/pf sound out/sfx.wav               # the sound track
out/pf film | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -i out/sfx.wav \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:v libx264 -crf 16 -preset medium -c:a aac -b:a 192k -movflags +faststart -t 15 out/film.mp4
```

On a 4-core Apple M4 the 450 frames render in about 21 seconds including the H.264 encode.

## Credits

`canvas.blood`, `type.blood` and the filters, mixer, loudness meter and WAV writer in `sound.blood` are adapted from [eSaadster/blood-tracking](https://github.com/eSaadster/blood-tracking) (MIT, copy in `licenses/`). JetBrains Mono is under the SIL OFL (`licenses/`). Everything else (cloud, camera, composition, post, score) is new.
