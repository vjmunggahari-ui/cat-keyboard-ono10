# Deny Everything: The Cat on the Keyboard

![Bounty](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)
![Rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/vjmunggahari-ui/cat-keyboard-ono10/rank.svg)
![Reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/vjmunggahari-ui/cat-keyboard-ono10/reward.svg)

Entry for the make.fun competition:
https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7

One 1024x1024 picture, drawn by a pure-stdlib Python program: a huge
orange tabby sits on a keyboard, caught mid-crime. Wide sideways eyes,
raised brows, a tiny "o" mouth, blush, and a tilted halo say "who, me?"
— while one paw shrugs at the viewer with pink toe-beans, the other paw
is still planted on glowing amber keys, and the monitor behind glows
with keyboard-mash gibberish and a green SENT pill. The message already
went out; the cat denies everything.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) to `/output/entry.png`, falling back to
`./output/entry.png` if `/output` is unwritable. Deterministic: no
random, no clock, no network, no third-party packages — a small
supersampled rasteriser plus zlib/struct PNG encoding.

## License

MIT — see [LICENSE](LICENSE).
