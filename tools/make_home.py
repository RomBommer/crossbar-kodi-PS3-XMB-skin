#!/usr/bin/env python3
"""Generate skin.crossbar/xml/Home.xml from the menu table below.

One vertical column (7100) holds every category's items; each item is visible only
while its category is selected on the bar (7000), so focus never leaves the column.
The Apps category adds a live directory (androidapp://sources/apps/) to the same
column through a second <content> tag, loaded only while Apps is selected.
"""
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "skin.crossbar", "xml", "Home.xml")

ANDROID = "System.Platform.Android"
SONY_INPUT = ("StartAndroidActivity(com.sony.dtv.tvx,android.intent.action.VIEW,"
              "vnd.android.cursor.item/channel,content://android.media.tv/passthrough/"
              "com.sony.dtv.tvinput.external%2F.ExternalTvInputService%2FHW{n})")

# Every new English label has an id in language/resource.language.en_gb/strings.po.
STRINGS = {'TV': 31700, 'Apps': 31701, 'Kodi settings': 31702, 'Skin settings': 31703, 'TV settings': 31704, 'Android TV settings': 31705, 'File manager': 31706, 'System information': 31707, 'Picture sources': 31708, 'Music sources': 31709, 'Continue watching': 31710, 'Video sources': 31711, 'Live TV': 31712, 'Sony TV app, last input': 31713, 'HDMI': 31714, 'Kodi Live TV': 31715, 'Kodi PVR': 31716, 'Get more apps': 31717, 'Google Play Store': 31718, 'Add-on browser': 31719, 'Install, update and manage add-ons': 31720, 'Power options': 31721}


def loc(text):
    """Kodi $LOCALIZE label for a table entry; stock $LOCALIZE labels pass through."""
    if not text or text.startswith("$"):
        return text
    if text.startswith("HDMI "):
        return "$LOCALIZE[%d] %s" % (STRINGS["HDMI"], text[5:])
    return "$LOCALIZE[%d]" % STRINGS[text]


# (id, label, icon, bar visibility)
CATEGORIES = [
    ("settings", "$LOCALIZE[5]", "settings", None),
    ("photo", "$LOCALIZE[1]", "photo", None),
    ("music", "$LOCALIZE[2]", "music", None),
    ("video", "$LOCALIZE[3]", "video", None),
    ("tv", "TV", "tv", ANDROID + " | System.HasPVRAddon"),
    ("apps", "Apps", "apps", ANDROID),
    ("addons", "$LOCALIZE[24001]", "addons", None),
    ("power", "$LOCALIZE[33060]", "power", None),
]

# category -> [(label, label2, icon, onclick, extra visibility)]
ITEMS = {
    "settings": [
        ("$LOCALIZE[5]", "Kodi settings", "settings", "ActivateWindow(Settings)", None),
        ("$LOCALIZE[166]", "Skin settings", "settings", "ActivateWindow(SkinSettings)", None),
        ("TV settings", "Android TV settings", "tv", "StartAndroidActivity(com.android.tv.settings,android.settings.SETTINGS)", ANDROID),
        ("$LOCALIZE[7]", "File manager", "folder", "ActivateWindow(FileManager)", None),
        ("$LOCALIZE[130]", "System information", "network", "ActivateWindow(SystemInfo)", None),
    ],
    "photo": [
        ("$LOCALIZE[1]", "Picture sources", "photo", "ActivateWindow(Pictures,sources://pictures/,return)", None),
    ],
    "music": [
        ("$LOCALIZE[133]", "", "music", "ActivateWindow(Music,musicdb://artists/,return)", "Library.HasContent(music)"),
        ("$LOCALIZE[132]", "", "music", "ActivateWindow(Music,musicdb://albums/,return)", "Library.HasContent(music)"),
        ("$LOCALIZE[134]", "", "music", "ActivateWindow(Music,musicdb://songs/,return)", "Library.HasContent(music)"),
        ("$LOCALIZE[744]", "Music sources", "folder", "ActivateWindow(Music,sources://music/,return)", None),
    ],
    "video": [
        ("$LOCALIZE[342]", "", "movies", "ActivateWindow(Videos,videodb://movies/titles/,return)", "Library.HasContent(movies)"),
        ("$LOCALIZE[20343]", "", "tvshows", "ActivateWindow(Videos,videodb://tvshows/titles/,return)", "Library.HasContent(tvshows)"),
        ("$LOCALIZE[626]", "Continue watching", "tvshows", "ActivateWindow(Videos,videodb://inprogresstvshows,return)", "Library.HasContent(tvshows)"),
        ("$LOCALIZE[744]", "Video sources", "folder", "ActivateWindow(Videos,sources://video/,return)", None),
    ],
    "tv": [
        ("Live TV", "Sony TV app, last input", "livetv", "StartAndroidActivity(com.sony.dtv.tvx)", ANDROID),
    ] + [
        ("HDMI %d" % n, "", "hdmi", SONY_INPUT.format(n=n), ANDROID) for n in (1, 2, 3, 4)
    ] + [
        ("Kodi Live TV", "Kodi PVR", "livetv", "ActivateWindow(TVChannels)", "System.HasPVRAddon"),
    ],
    "apps": [
        ("Get more apps", "Google Play Store", "store", "StartAndroidActivity(com.android.vending)", ANDROID),
    ],
    "addons": [
        ("$LOCALIZE[1037]", "", "video", "ActivateWindow(Videos,addons://sources/video/,return)", None),
        ("$LOCALIZE[1038]", "", "music", "ActivateWindow(Music,addons://sources/audio/,return)", None),
        ("$LOCALIZE[1043]", "", "apps", "ActivateWindow(Programs,addons://sources/executable/,return)", None),
        ("$LOCALIZE[1036]", "", "favourites", "ActivateWindow(Favourites)", None),
        ("Add-on browser", "Install, update and manage add-ons", "addons", "ActivateWindow(AddonBrowser)", None),
    ],
    "power": [
        ("$LOCALIZE[33060]", "Power options", "power", "ActivateWindow(ShutdownMenu)", None),
        ("$LOCALIZE[360]", "", "power", "ActivateScreensaver", None),
    ],
}

SEL = "String.IsEqual(Container(7000).ListItem.Property(id),%s)"
FIRST, LAST = CATEGORIES[0][0], CATEGORIES[-1][0]


def item(label, label2, icon, onclick, visible, indent):
    t = "\t" * indent
    out = [t + "<item>", t + "\t<label>%s</label>" % escape(loc(label))]
    if label2:
        out.append(t + "\t<label2>%s</label2>" % escape(loc(label2)))
    out.append(t + "\t<icon>crossbar/icons/%s.png</icon>" % icon)
    out.append(t + "\t<onclick>%s</onclick>" % escape(onclick))
    if visible:
        out.append(t + "\t<visible>%s</visible>" % escape(visible))
    out.append(t + "</item>")
    return out


def main():
    L = []
    a = L.append
    a('<?xml version="1.0" encoding="UTF-8"?>')
    a("<!-- Generated by tools/make_home.py. Edit the table there, not this file. -->")
    a("<!-- CrossBar home: categories across (7000), one column down (7100). -->")
    a("<window>")
    a("\t<defaultcontrol always=\"true\">7100</defaultcontrol>")
    a("\t<backgroundcolor>background</backgroundcolor>")
    # SetFocus acts on the topmost window, so skip it while a dialog is up
    a('\t<onload condition="String.IsEmpty(Window(home).Property(crossbar_init)) + !System.HasActiveModalDialog">SetFocus(7000,3,absolute)</onload>')
    a('\t<onload condition="!System.HasActiveModalDialog">SetProperty(crossbar_init,1,home)</onload>')
    a('\t<onload condition="!Skin.HasSetting(crossbar_sounds_offered) + System.HasAddon(resource.uisounds.crossbar) + !System.HasActiveModalDialog">AlarmClock(crossbar_sounds,ActivateWindow(1120),00:00:15,silent)</onload>')
    a('\t<onunload>CancelAlarm(crossbar_sounds,silent)</onunload>')
    a("\t<controls>")
    a("\t\t<include>DefaultBackground</include>")
    a("\t\t<include>CrossBarClock</include>")
    # bar
    a("")
    a("\t\t<!-- Category bar: never focused; the column drives it with Control.Move -->")
    a('\t\t<control type="fixedlist" id="7000">')
    a("\t\t\t<left>180</left><top>250</top><width>1740</width><height>220</height>")
    a("\t\t\t<orientation>horizontal</orientation>")
    a("\t\t\t<focusposition>1</focusposition>")
    a('\t\t\t<scrolltime tween="cubic" easing="out">240</scrolltime>')
    a("\t\t\t<onfocus>SetFocus(7100)</onfocus>")
    a('\t\t\t<itemlayout width="220" height="220">')
    a('\t\t\t\t<include content="CrossBarCategoryLayout">')
    a('\t\t\t\t\t<param name="selected" value="String.IsEqual(ListItem.Property(id),Container(7000).ListItem.Property(id))"/>')
    a("\t\t\t\t</include>")
    a("\t\t\t</itemlayout>")
    a('\t\t\t<focusedlayout width="220" height="220">')
    a('\t\t\t\t<include content="CrossBarCategoryLayout">')
    a('\t\t\t\t\t<param name="selected" value="true"/>')
    a("\t\t\t\t</include>")
    a("\t\t\t</focusedlayout>")
    a("\t\t\t<content>")
    for cid, label, icon, vis in CATEGORIES:
        a("\t\t\t\t<item>")
        a("\t\t\t\t\t<label>%s</label>" % escape(loc(label)))
        a("\t\t\t\t\t<icon>crossbar/icons/%s.png</icon>" % icon)
        a('\t\t\t\t\t<property name="id">%s</property>' % cid)
        a("\t\t\t\t\t<onclick>noop</onclick>")
        if vis:
            a("\t\t\t\t\t<visible>%s</visible>" % escape(vis))
        a("\t\t\t\t</item>")
    a("\t\t\t</content>")
    a("\t\t</control>")
    # column
    a("")
    a("\t\t<!-- The column: left/right move the bar, then jump to the top item -->")
    a('\t\t<control type="fixedlist" id="7100">')
    a("\t\t\t<left>400</left><top>470</top><width>1400</width><height>610</height>")
    a("\t\t\t<orientation>vertical</orientation>")
    a("\t\t\t<focusposition>0</focusposition>")
    a('\t\t\t<scrolltime tween="cubic" easing="out">220</scrolltime>')
    a('\t\t\t<onleft condition="!%s">Control.Move(7000,-1)</onleft>' % (SEL % FIRST))
    a("\t\t\t<onleft>SetFocus(7100,0,absolute)</onleft>")
    a('\t\t\t<onright condition="!%s">Control.Move(7000,1)</onright>' % (SEL % LAST))
    a("\t\t\t<onright>SetFocus(7100,0,absolute)</onright>")
    a("\t\t\t<onup>noop</onup>")
    a("\t\t\t<ondown>noop</ondown>")
    a('\t\t\t<itemlayout height="120" width="1400">')
    a("\t\t\t\t<include>CrossBarItemLayout</include>")
    a("\t\t\t</itemlayout>")
    a('\t\t\t<focusedlayout height="150" width="1400">')
    a("\t\t\t\t<include>CrossBarItemFocusedLayout</include>")
    a("\t\t\t</focusedlayout>")
    a("\t\t\t<content>")
    for cid, _, _, _ in CATEGORIES:
        a("\t\t\t\t<!-- %s -->" % cid)
        for label, label2, icon, onclick, extra in ITEMS[cid]:
            vis = SEL % cid + (" + [%s]" % extra if extra else "")
            L.extend(item(label, label2, icon, onclick, vis, 4))
    a("\t\t\t</content>")
    a("\t\t\t<!-- Installed Android apps, live; empty path unless Apps is selected -->")
    a('\t\t\t<content target="programs" sortby="label" sortorder="ascending">$VAR[CrossBarAppsPath]</content>')
    a("\t\t</control>")
    a("\t</controls>")
    a("</window>")
    with open(OUT, "w", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
