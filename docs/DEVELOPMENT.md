# Development

## Project layout

```
themes/                  Ready-to-use theme files. Built by scripts/build-theme.py,
                         except homebrew-channel-colors.json: the base palette the
                         build reads, edited by hand. It is not a theme to install.
src/
  hbc-bubbles-fast.css   The rising background bubbles, GPU-friendly. Used by default.
  hbc-bubbles.css        The original bubble animation, kept for switching back.
  hbc-theme.css          The Homebrew Channel styling for T3 Code's layout.
scripts/
  build-theme.py         Holds the palettes and the list of themes. Merges them with
                         the CSS, backgrounds and bubbles into themes/.
  make-backgrounds.py    Makes the recolored AVIF backgrounds and tinted bubbles.
                         Needs Pillow 11.3 or newer.
assets/
  source/                The original Homebrew Channel background and bubble art,
                         and the skull for the Pirate theme.
  generated/             The AVIF backgrounds and tinted WebP bubbles the themes embed.
  previews/              Screenshots of each theme for the README.
```

The dark palette of the main theme comes from `themes/homebrew-channel-colors.json`.
Every color variation is tinted from it.

## Build

After editing a CSS file or a palette, rebuild the themes and apply one:

```sh
python scripts/build-theme.py
t3 theme set ./themes/homebrew-channel.json
```

`t3 theme set` publishes the file under its file name as the theme id and makes it
the active theme. `t3 theme show` prints the active theme. Published copies live in
`~/.t3/userdata/themes/` on macOS and `%USERPROFILE%\.t3\userdata\themes\` on Windows.
After the first publish, switch by id: `t3 theme set homebrew-channel-pink`.

The build script minifies the CSS inside each theme file. The files in `src/` keep their comments.

## Install every theme

macOS:

```sh
for f in themes/*.json; do
  case "$f" in *-colors.json) continue ;; esac
  t3 theme set "$f"
done
t3 theme set homebrew-channel
```

Windows PowerShell:

```powershell
Get-ChildItem themes\*.json -Exclude *-colors.json | ForEach-Object { t3 theme set $_.FullName }
t3 theme set homebrew-channel
```

## Add a color variation

1. Add a background entry to `VARIATIONS` and a bubble entry to `BUBBLE_TINTS`
   in `scripts/make-backgrounds.py`.
2. Add a palette and a `variation(...)` entry to `THEMES` in `scripts/build-theme.py`,
   and a description and preview image to `DESCRIPTIONS` in the same file.
3. Run both scripts:

   ```sh
   pip install "pillow>=11.3"
   python scripts/make-backgrounds.py
   python scripts/build-theme.py
   ```

The Pirate theme is the grey variation with skulls for bubbles. `SKULL_OPACITY` in
`scripts/make-backgrounds.py` sets how bright the skulls are.

## Performance

The bubbles move with GPU-composited `translate` animations, and the theme uses no
`backdrop-filter` blur. On a typical desktop, T3 Code's power use stays low to moderate
while idle. Scrolling and moving the mouse raise it for a moment, as in any app.

The original bubble animation is closer to the Homebrew Channel but repaints the whole
window every frame. To switch back to it, see the comment at the top of
`src/hbc-bubbles-fast.css` and `CSS_FILES` in `scripts/build-theme.py`.

## Release a new version

Rebuild the themes, commit them to `main`, then push a version tag:

```sh
git tag v1.2.3   # the next version number
git push origin v1.2.3
```

`.github/workflows/release.yml` then creates a release with every theme file attached.
The download links in the README always point to the latest release.

## Limits

- Color values must be hex (`#rgb` or `#rrggbb`).
- Keep the `css` field under 50,000 characters. The build script stops if a theme is longer. T3 Code allows 100,000 since v0.1.11, but older versions stop at 50,000.
- CSS `url()` accepts only `data:` URLs, so the backgrounds and bubbles are embedded.
- CSS cannot reach the terminal text, the file tree or diff internals. Those use the color roles.
