<p align="center">
  <img src="docs/hero.gif" alt="Kodi 21 starting up into the CrossBar home screen: categories across, items down, over a slow wave" width="800">
</p>

# CrossBar

**A PS3-style cross menu for Kodi 21.** Categories run across the screen, items run down, and a slow wave drifts behind them. On Android TV the same menu also opens your apps, the Play Store and the TV's HDMI inputs.

[Download for Kodi 21](../../releases/latest) | [Kodi 22 build](../../releases/tag/v0.4.1) | [Install](#install) | [What works where](#what-works-where) | [Roadmap](#roadmap)

People have asked for a PS3 XMB skin for XBMC and Kodi since at least 2007, and tried to build one since 2006. Skins were started in 2006 (a PSP cross menu), 2007 (a test layout) and 2010 (a seven-page work-in-progress thread whose author last wrote, in March 2012, "XMB is still on the cards"). None of those three was released as a working cross menu. The closest released work is a PS4-style skin with an XMB-style bar (2014, patched by its community until 2025). I did not find a maintained PS3 cross-menu skin for Kodi 20, 21 or 22 in the forum threads and GitHub searches I could read.

CrossBar is a small home screen, built on Kodi's default skin, that you can install from a zip.

Not affiliated with or endorsed by Sony. It contains no Sony code, artwork or sounds.

## What it does

- **Cross menu home screen.** Left and right change category (Settings, Pictures, Music, Videos, TV, Apps, Add-ons, Power). Up and down move through that category's items. Select opens, Back returns. It takes whatever input Kodi takes: a TV remote, a keyboard or a game controller.
- **Animated wave background.** Three image layers scroll at different speeds. The wave is hidden while a video plays and can be switched off in Skin Settings.
- **Background colour that changes on its own.** Twelve colours. Pick one, or let it change each month, each week or each day. An optional dim runs from 7 PM to 6 AM.
- **The rest is Estuary.** Past the home screen, lists and dialogs keep Estuary's layouts on the CrossBar background with glass-white highlights. Estuary's colour schemes, background patterns and home-menu toggles are removed.
- **Menu sounds.** A separate sound pack with seven short sounds (move, select, back, menus, dialogs, notifications). About 15 seconds after the home screen loads, CrossBar asks once whether to switch them on. It stops asking after you press Yes or No.

### On Android TV and Google TV

- **Apps column.** Lists the apps Kodi can launch, with icons, from Kodi's `androidapp://sources/apps/` source. Newly installed apps show up without editing anything. The first tile opens the Play Store.
- **HDMI 1 to 4 tiles.** Each tile asks the TV's own input app to switch input, through the Android TV input framework. The shipped tiles call Sony's TV app with Sony's input ids, so they only work on Sony sets as shipped (see [TV inputs on other brands](#tv-inputs-on-other-brands)).
- **TV settings tile.** Opens Android's settings screen from inside Kodi.

### What it does not do

- No ROM launcher. Kodi's own Games window is still there; CrossBar adds no game items.
- No shader ribbon. The wave is three images.
- No per-item submenus or theme packs.

## Install

You need Kodi 21 (Omega): use the latest release. For Kodi 22 (Piers), use [release 0.4.1](../../releases/tag/v0.4.1); it is marked pre-release because Kodi 22 itself is still a release candidate. The two skin versions do not mix: Kodi 21 will not install 0.4.x, and Kodi 22 should get 0.4.1.

1. Download both zips from [Releases](../../releases/latest): `resource.uisounds.crossbar-x.y.z.zip` and `skin.crossbar-x.y.z.zip`.
2. In Kodi: **Settings > System > Add-ons > Unknown sources** on.
3. **Settings > Add-ons > Install from zip file.** Install the sounds zip first, then the skin zip.
4. Say **Yes** to switch to the skin, and **Yes** again to keep it (Kodi asks within 10 seconds).

To go back: **Settings > Interface > Skin > Estuary.**

**Android 11 and later:** if Install from zip file shows an empty Download folder, Kodi has not been given access to files. Grant Kodi "All files access" in the TV's app settings, then fully quit Kodi and open it again. The menu path differs by brand.

## What works where

| Setup | Status |
|---|---|
| Kodi 21.2 on Linux (Debian 13 test container) | Author-tested: home screen, 29 windows opened, video playback, sound prompt, skin settings. One error in the Kodi log, from Estuary's unchanged Weather window when no weather add-on is set up |
| Kodi 21.2 on a Sony Bravia Google TV | Installed and in use. Every tile tried on this set works, including the Apps column, HDMI inputs and TV settings |
| Other Android TV and Google TV devices | Not tested. The Apps column uses a standard Kodi source. HDMI tiles need that brand's TV app and input ids |
| Windows, macOS, LibreELEC | Not tested. Apps, HDMI, the Sony TV app and TV settings appear only on Android. The TV category also appears wherever a PVR add-on is installed |
| Kodi 22.0 RC2 on Linux (Debian experimental, test container) | Author-tested with 0.4.0: first install from the release zip, keep-skin prompt, sounds prompt and sound pack, 29 windows opened, H.264 and HEVC playback, wave hidden during video. No errors in the Kodi log after CrossBar loads. 0.4.1 re-checked: 24 windows, no new log errors. Not yet tried on Android |

The layout is 1920x1080, 16:9; Kodi scales it to other resolutions. If the menus feel slow on your device, turn the wave off in **Skin Settings > General**.

If you try it on something else, please [open a device report](../../issues/new/choose). I will add rows from reports.

## Screenshots

| | |
|---|---|
| ![Videos category](docs/screenshot-videos.png) | ![Music category](docs/screenshot-music.png) |
| ![Skin settings](docs/screenshot-settings.png) | ![Add-ons category](docs/screenshot-addons.png) |

These are from the Linux build, where the TV and Apps columns are hidden. On Android TV they sit between Videos and Add-ons. Colours differ by month; December is red.

## TV inputs on other brands

The shipped HDMI tiles call Sony's TV app (`com.sony.dtv.tvx`) with Sony's passthrough input ids (`com.sony.dtv.tvinput.external/.ExternalTvInputService/HW1` to `HW4`). For another brand:

1. List your TV's inputs: `adb shell dumpsys tv_input`
2. Replace both the app and the ids in `SONY_INPUT` in `tools/make_home.py`
3. Run `python3 tools/make_home.py` and `./build.sh`

If you get a brand working, send the app name and ids in an issue or pull request and they can ship as an option.

## Changing the menu

`skin.crossbar/xml/Home.xml` is generated. Edit the `CATEGORIES` and `ITEMS` tables in `tools/make_home.py`, then run it.

How it works, for skinners: one vertical list holds every item, and each item is visible only while its category is selected on the bar. The Apps directory is a second `<content>` tag on the same list, filled only while Apps is selected.

CrossBar's wave, icons, backgrounds and sounds are generated by `python3 tools/make_assets.py skin.crossbar` (Python 3 with Pillow and numpy). The generator is seeded, so a rebuild with the same library versions should match.

## Roadmap

- Kodi 22 (Piers) release. Team Kodi reviewed the skin for the official add-on repository in December 2026 and declined it as an Estuary mod rather than a new skin, so it will stay on GitHub releases and a Kodi forum thread
- Sounds bundled inside the skin (one zip instead of two)
- TV apps and input ids for more brands, from user reports
- More translations (the 44 new menu strings are English only for now; the rest uses Kodi's existing translations)

## Contributing

Bug reports with a device model and Kodi version are the most useful thing you can send. Pull requests are welcome, especially TV input ids and translations.

## Credits and license

Built on [Estuary](https://github.com/xbmc/xbmc/tree/master/addons/skin.estuary) by phil65 and Ichabod Fletchman (Team Kodi). Skin XML is GPL-2.0-or-later. Artwork inherited from Estuary is CC BY-SA 4.0, except two sample photos in `extras/home-images/` that Estuary ships as CC0 (see that folder's LICENSE). CrossBar's own artwork and sounds are GPL-2.0-or-later. The full GPL text is in [`LICENSE`](LICENSE); the per-add-on details are in `skin.crossbar/LICENSE.txt` and `resource.uisounds.crossbar/LICENSE.txt`.

CrossBar is an independent hobby project. It is not affiliated with or endorsed by Sony or Team Kodi. "PS3", "PlayStation" and "XMB" are trademarks of Sony Interactive Entertainment and are used here only to describe the style of menu.
