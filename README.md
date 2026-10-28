# CrossBar

A cross-layout home screen skin for Kodi 21 (Omega): categories across the screen,
items down, over a slow animated wave whose color follows the month and dims in the
evening.

On Android TV it also fixes the two things stock Kodi skins do not do:

- **Apps on the home menu.** The Apps column lists every installed Android app with its
  icon, live from Kodi's `androidapp://sources/apps/` source. Apps installed from the
  Play Store appear on their own; the Play Store itself is in the list.
- **TV inputs on the home menu.** HDMI 1-4 and Live TV open through the standard Android
  TV input framework (`content://android.media.tv/passthrough/<input id>` viewed by the
  TV app), using Kodi's `StartAndroidActivity` builtin.

![Home](docs/screenshot-home.png)

## Install

1. Download `skin.crossbar-<version>.zip` and `resource.uisounds.crossbar-<version>.zip`
   from Releases (or run `./build.sh`).
2. Kodi: Settings > System > Add-ons > enable Unknown sources.
3. Settings > Add-ons > Install from zip file > pick each zip.
4. Settings > Interface > Skin > CrossBar. Optional: Interface > Sounds > CrossBar UI Sounds.

## TV input ids

The shipped input ids are the Sony Bravia layout
(`com.sony.dtv.tvinput.external/.ExternalTvInputService/HW1..HW4`, opened by
`com.sony.dtv.tvx`). Other brands use other ids; list yours with
`adb shell dumpsys tv_input` and edit the TV column in `xml/Home.xml`.

## Controls

Left/right change category, up/down move through the column, select opens, back returns.

## Build the artwork

All CrossBar artwork and sounds are generated from scratch:

    python3 tools/make_assets.py skin.crossbar

Requires Python 3 with Pillow and numpy. Output is deterministic.

## Credits and license

Built on Estuary by phil65 and Ichabod Fletchman (Team Kodi). XML under GPL-2.0-or-later,
inherited Estuary artwork under CC BY-SA 4.0, CrossBar artwork and sounds under
GPL-2.0-or-later. See `skin.crossbar/LICENSE.txt`.

CrossBar is an independent project. It is not affiliated with or endorsed by Sony, and
contains no Sony code, firmware, artwork or sounds.
