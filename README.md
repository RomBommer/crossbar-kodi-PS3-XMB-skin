# CrossBar

A cross-layout home screen skin for Kodi 21 (Omega): categories across the screen,
items down, over a slow animated wave whose color follows the month and dims in the
evening. Every other window and dialog (media lists, settings, power menu) uses the
same background with glass-white highlights. Skin Settings can fix the background to
one of twelve colors instead of following the month.

On Android TV it also fixes the two things stock Kodi skins do not do:

- **Apps on the home menu.** The Apps column starts with "Get more apps" (Play Store) and
  then lists every installed Android app with its icon, live from Kodi's
  `androidapp://sources/apps/` source. Apps installed from the Play Store appear on their
  own. Selecting one runs `StartAndroidActivity(<package>)`.
- **TV inputs on the home menu.** HDMI 1-4 and Live TV open through the standard Android
  TV input framework (`content://android.media.tv/passthrough/<input id>` viewed by the
  TV app), using Kodi's `StartAndroidActivity` builtin.

![Home](docs/screenshot-home.png)

## Install

1. Download `skin.crossbar-<version>.zip` and `resource.uisounds.crossbar-<version>.zip`
   from Releases (or run `./build.sh`).
2. Kodi: Settings > System > Add-ons > enable Unknown sources.
3. Settings > Add-ons > Install from zip file > pick the sounds zip first, then the skin zip.
4. Settings > Interface > Skin > CrossBar. On the first visit to the home screen CrossBar
   offers to switch on its menu sounds (pick "CrossBar UI Sounds"); Skin Settings has the
   same button later.

## TV input ids

The shipped input ids are the Sony Bravia layout
(`com.sony.dtv.tvinput.external/.ExternalTvInputService/HW1..HW4`, opened by
`com.sony.dtv.tvx`). Other brands use other ids; list yours with
`adb shell dumpsys tv_input` and edit `SONY_INPUT` in `tools/make_home.py`.

## Editing the menu

`xml/Home.xml` is generated. Edit the `CATEGORIES` and `ITEMS` tables in
`tools/make_home.py`, then run `python3 tools/make_home.py`.

How it works: one vertical list (id 7100) holds every item, each visible only while its
category is selected on the bar (id 7000), so focus never leaves the column. The apps
directory is a second `<content>` in the same list whose path (`$VAR[CrossBarAppsPath]`)
is only set while Apps is selected.

## Settings

Skin settings > General: animated wave background on/off, evening dim on/off.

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
