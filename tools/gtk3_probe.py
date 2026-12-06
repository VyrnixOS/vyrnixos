#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
# SPDX-License-Identifier: MIT
"""Rendert eine GTK3-Widgetprobe offscreen als PNG.

Aufruf (Theme nur temporär über XDG_DATA_DIRS einbinden):
  mkdir -p /tmp/x/themes && ln -s $PWD/theme/vyrnix-gtk-theme /tmp/x/themes/
  XDG_DATA_DIRS=/tmp/x:/usr/share GTK_THEME=vyrnix-gtk-theme python3 tools/gtk3_probe.py probe.png
"""
import sys, gi
gi.require_version('Gtk','3.0'); from gi.repository import Gtk, GLib
out = sys.argv[1]
w = Gtk.OffscreenWindow()
outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
hb = Gtk.HeaderBar(title="Vyrnix – GTK3", subtitle="Widget-Probe", show_close_button=True)
hb.pack_start(Gtk.Button(label="Öffnen")); outer.pack_start(hb, False, False, 0)
pan = Gtk.Box(spacing=0); outer.pack_start(pan, True, True, 0)
side = Gtk.ListBox(); side.get_style_context().add_class("sidebar")
for t in ["Dokumente", "Bilder", "Musik"]:
    side.add(Gtk.Label(label=t, xalign=0, margin=8))
side.select_row(side.get_row_at_index(1)); side.set_size_request(130, -1); pan.pack_start(side, False, False, 0)
g = Gtk.Grid(row_spacing=10, column_spacing=10, margin=14); pan.pack_start(g, True, True, 0)
b1 = Gtk.Button(label="Normal"); b2 = Gtk.Button(label="Vorschlag"); b2.get_style_context().add_class("suggested-action")
b3 = Gtk.Button(label="Löschen"); b3.get_style_context().add_class("destructive-action")
b4 = Gtk.ToggleButton(label="Gedrückt", active=True); b5 = Gtk.Button(label="Inaktiv", sensitive=False)
for i, b in enumerate([b1, b2, b3, b4, b5]): g.attach(b, i, 0, 1, 1)
e = Gtk.Entry(text="Eingabefeld"); g.attach(e, 0, 1, 2, 1)
e2 = Gtk.Entry(placeholder_text="Platzhalter"); g.attach(e2, 2, 1, 2, 1)
sw1 = Gtk.Switch(active=True); sw2 = Gtk.Switch(active=False); g.attach(sw1, 0, 2, 1, 1); g.attach(sw2, 1, 2, 1, 1)
c1 = Gtk.CheckButton(label="Check", active=True); c2 = Gtk.RadioButton(label="Radio"); g.attach(c1, 2, 2, 1, 1); g.attach(c2, 3, 2, 1, 1)
sc = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1); sc.set_value(60); sc.set_draw_value(False); g.attach(sc, 0, 3, 3, 1)
pb = Gtk.ProgressBar(fraction=0.45); g.attach(pb, 3, 3, 2, 1)
store = Gtk.ListStore(str, str); [store.append(r) for r in [("Datei A", "12 KB"), ("Datei B", "3 MB"), ("Datei C", "640 B")]]
tv = Gtk.TreeView(model=store)
for i, t in enumerate(["Name", "Größe"]): tv.append_column(Gtk.TreeViewColumn(t, Gtk.CellRendererText(), text=i))
tv.get_selection().select_path(Gtk.TreePath(1)); g.attach(tv, 0, 4, 3, 1)
lk = Gtk.LinkButton(uri="https://vyrnixos.org", label="Link"); g.attach(lk, 3, 4, 1, 1)
err = Gtk.Label(label="Fehlertext"); err.get_style_context().add_class("error"); g.attach(err, 4, 4, 1, 1)
w.add(outer); w.set_default_size(720, 420); w.show_all()
def snap():
    w.get_pixbuf().savev(out, "png", [], []); Gtk.main_quit(); return False
GLib.timeout_add(600, snap); Gtk.main()
