#!/usr/bin/env python3
"""video11 - Format C (video siap, overlay sahaja).

Hanya tambah: hook (chip + headline 2 baris + sub-headline), infografik PACE,
dan pills. Video & audio asal tidak diubah (tiada zoom/vignette/kilatan/bar,
tiada caption, tiada SFX).
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DUR = 72.6

ICON = {
    "ok": '<svg viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "no": '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>',
    "down": '<svg viewBox="0 0 24 24"><path d="M12 4v15M5 12l7 7 7-7" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

# Pills: kumpulan ikut ayat VO. Setiap pill: (masa muncul, teks, warna, ikon).
# Warna: g=hijau(manfaat) y=kuning(masa/harga/CTA) p=pink(kalori) r=merah(x/rugi) w=putih(sokongan)
# Pill pertama y=480, bertindan 552 & 624 bila ayat bersambung. Hilang bila ayat seterusnya bermula.
PILLS = [
    (41.04, [(35.22, "PACE PENTING KE?", "w", None),
             (37.42, "SEBENARNYA TAK PENTING", "r", "no"),
             (39.38, "TERUTAMA UNTUK BEGINNERS", "w", None)]),
    (45.06, [(41.04, "ADA ELEMEN LEBIH PENTING", "w", None),
             (43.08, "KASUT YANG KORANG PAKAI", "g", "ok")]),
    (48.88, [(45.06, "KASUT TAPAK KERAS", "r", "no"),
             (46.45, "TAPAK KAKI CEPAT PEDIH", "r", "no")]),
    (54.32, [(48.88, "CUSHION SUPPORTIVE", "g", "ok"),
             (52.06, "FOAM PADAT & SERAP HENTAKAN", "g", "ok")]),
    (60.64, [(54.32, "BERAT 100KG+ PUN OK", "g", "ok"),
             (57.76, "TAPAK KAKI & LUTUT SELESA", "g", "ok")]),
    (65.48, [(60.64, "KAIN BREATHABLE", "g", "ok"),
             (62.40, "SELESA PAGI SAMPAI PETANG", "y", None)]),
    (69.70, [(65.48, "HARGA TENGAH PROMO", "y", None),
             (67.12, "PALING MURAH TAHUN NI", "y", None),
             (68.46, "RUGI TAK GRAB!", "r", "no")]),
    (DUR, [(69.70, "PILIH WARNA DI BEG KUNING", "y", "down")]),
]
PILL_Y = [480, 552, 624]


def pills_html():
    out, js = [], []
    for gi, (end, items) in enumerate(PILLS):
        g0 = items[0][0]
        rows = []
        for pi, (t, text, col, ic) in enumerate(items):
            pid = f"p{gi}_{pi}"
            icon = f'<i>{ICON[ic]}</i>' if ic else ""
            rows.append(f'<div class="pill c-{col}" id="{pid}" style="top:{PILL_Y[pi]}px"><span>{icon}{text}</span></div>')
            js.append(f'tl.set("#{pid}",{{opacity:0}},0);')
            js.append(f'tl.fromTo("#{pid}",{{opacity:0,y:14,scale:0.9}},{{opacity:1,y:0,scale:1,duration:0.22,ease:"back.out(2.2)",immediateRender:false}},{t:.2f});')
        out.append(f'      <div id="pg{gi}" class="clip pills" data-start="{g0:.2f}" data-duration="{end-g0:.2f}" data-track-index="{10+gi}">\n        '
                   + "\n        ".join(rows) + "\n      </div>")
    return "\n".join(out), "\n      ".join(js)


TEMPLATE = r"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Anton"; src: url("assets/fonts/Anton-latin.woff2") format("woff2"); font-weight: 400; font-display: block; }
      @font-face { font-family: "Montserrat"; src: url("assets/fonts/Montserrat-latin.woff2") format("woff2"); font-weight: 100 900; font-display: block; }
      :root { --pink: #ff2e7e; --neon: #c6ff00; --yellow: #ffd400; --red: #ff3b30; --orange: #ff8a00;
              --font-display: "Anton", sans-serif; --font-label: "Montserrat", sans-serif; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      .clip { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      video.main { object-fit: cover; }
      .display { font-family: var(--font-display); text-transform: uppercase; line-height: 1.0; color: #fff;
                 -webkit-text-stroke: 6px #000; paint-order: stroke fill; }
      .lbl { font-family: var(--font-label); font-weight: 900; text-transform: uppercase; }

      /* HOOK: chip 30px + headline 75px (2 baris: neon / putih) + sub-headline 40px atas blok pink condong */
      #hook .chip { position: absolute; top: 330px; left: 120px; right: 120px; text-align: center; }
      #hook .chip span { display: inline-block; background: var(--yellow); color: #000; font-size: 30px; padding: 8px 22px 7px;
                         border-radius: 999px; border: 4px solid #000; box-shadow: 4px 4px 0 #000; }
      #hook .h { position: absolute; top: 410px; left: 120px; right: 120px; text-align: center; font-size: 75px; }
      #hook .h div { display: block; }
      #hook .h .l1 { color: var(--neon); }
      #hook .sub { position: absolute; top: 590px; left: 120px; right: 120px; text-align: center; }
      #hook .sub span { display: inline-block; font-family: var(--font-display); font-size: 40px; color: #fff; text-transform: uppercase;
                        background: var(--pink); padding: 6px 26px 4px; transform: rotate(-3deg); border: 4px solid #000;
                        box-shadow: 5px 5px 0 #000; letter-spacing: 0.02em; }

      /* INFOGRAFIK PACE (diskala 85%) */
      .sc { position: absolute; inset: 0; transform: scale(0.85); transform-origin: 540px 300px; }
      .card { position: absolute; left: 120px; width: 840px; top: 300px; background: rgba(10,10,12,.86);
              border: 4px solid #000; border-radius: 26px; box-shadow: 0 10px 30px rgba(0,0,0,.45); padding: 22px 26px 24px; }
      .card .top { display: flex; align-items: center; gap: 14px; }
      .badge { display: inline-flex; align-items: center; justify-content: center; width: 54px; height: 54px; border-radius: 50%;
               background: var(--pink); color: #fff; font-family: var(--font-display); font-size: 34px; border: 3px solid #fff; }
      .card .ttl { font-family: var(--font-display); font-size: 75px; line-height: 1; color: var(--neon); }
      .card .eq { font-family: var(--font-display); font-size: 40px; line-height: 1; color: #fff; text-transform: uppercase; }
      .card .def { font-family: var(--font-label); font-weight: 800; font-size: 24px; color: rgba(255,255,255,.8);
                   text-transform: uppercase; letter-spacing: .04em; margin-top: 10px; }
      .vs { display: flex; gap: 14px; margin-top: 18px; align-items: stretch; height: 184px; overflow: hidden; }
      .vs .col { flex: 1; border-radius: 18px; padding: 14px 16px 16px; background: rgba(255,255,255,.08); border: 3px solid rgba(255,255,255,.22); }
      .vs .col.hl { border-color: var(--neon); background: rgba(198,255,0,.12); }
      .vs .col .k { font-family: var(--font-label); font-weight: 900; font-size: 22px; color: rgba(255,255,255,.85); letter-spacing: .06em; display: flex; align-items: center; gap: 10px; }
      .vs .col .k svg { width: 40px; height: 40px; }
      .vs .col .v { font-family: var(--font-display); font-size: 44px; line-height: 1.05; color: #fff; margin-top: 8px; text-transform: uppercase; }
      .vs .col .v b { font-weight: 400; color: var(--yellow); }
      .vs .col.hl .v b { color: var(--neon); }
      .vs .mid { align-self: center; font-family: var(--font-display); font-size: 36px; color: var(--pink); }

      .tbl .hdr { font-family: var(--font-label); font-weight: 900; font-size: 25px; color: #fff; letter-spacing: .05em; text-transform: uppercase;
                  display: flex; justify-content: space-between; align-items: center; }
      .tbl .hdr em { font-style: normal; color: var(--neon); }
      .row { display: flex; align-items: center; gap: 14px; margin-top: 16px; height: 82px; overflow: hidden; }
      .row .pc { width: 168px; flex: none; font-family: var(--font-display); font-size: 50px; line-height: 1; color: #fff; }
      .row .pc small { font-family: var(--font-label); font-weight: 900; font-size: 24px; color: rgba(255,255,255,.75); display: block; letter-spacing: .08em; }
      .row .trk { flex: 1; position: relative; height: 62px; }
      .row .bar { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 12px; transform-origin: 0 50%; display: flex; align-items: center; padding-left: 16px;
                  font-family: var(--font-display); font-size: 36px; color: #000; white-space: nowrap; }
      .row .note { position: absolute; top: 50%; transform: translateY(-50%); font-family: var(--font-label); font-weight: 900; font-size: 22px;
                   color: #fff; text-transform: uppercase; line-height: 1.15; white-space: nowrap; }
      .tbl .foot { margin-top: 18px; display: flex; align-items: center; gap: 12px; font-family: var(--font-label); font-weight: 900; font-size: 24px;
                   color: #000; background: var(--neon); border-radius: 12px; padding: 0 16px; height: 52px; overflow: hidden; text-transform: uppercase; }
      .tbl .foot svg { width: 30px; height: 30px; }

      /* PILLS: Montserrat Black 30px, y=480 / 552 / 624 */
      .pill { position: absolute; left: 0; right: 0; text-align: center; }
      .pill span { display: inline-flex; align-items: center; gap: 10px; font-family: var(--font-label); font-weight: 900; font-size: 30px;
                   line-height: 1; text-transform: uppercase; padding: 13px 26px 12px; border-radius: 999px; border: 4px solid #000;
                   box-shadow: 4px 4px 0 #000; }
      .pill i { display: inline-flex; width: 30px; height: 30px; }
      .pill i svg { width: 100%; height: 100%; }
      .c-g span { background: var(--neon); color: #000; }
      .c-y span { background: var(--yellow); color: #000; }
      .c-p span { background: var(--pink); color: #fff; }
      .c-r span { background: var(--red); color: #fff; }
      .c-w span { background: #fff; color: #000; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-fps="60" data-width="1080" data-height="1920">
      <!-- VIDEO ASAL (tidak diubah) + AUDIO ASAL 100% -->
      <video id="main" class="clip main" src="assets/src/main.mp4" data-start="0" data-duration="__DUR__" data-media-start="0" data-track-index="0" muted playsinline></video>
      <audio id="orig" src="assets/audio/orig.wav" data-start="0" data-duration="__DUR__" data-media-start="0" data-volume="1"></audio>

      <!-- HOOK 0 - 6.83 (potongan pertama) -->
      <div id="hook" class="clip" data-start="0" data-duration="6.83" data-track-index="2">
        <div class="chip"><span class="lbl">Baru nak start jogging?</span></div>
        <div class="h display"><div class="l1">3 TERMS JOGGING</div><div class="l2">WAJIB KORANG TAHU!</div></div>
        <div class="sub"><span>Sebelum mula lari tahun baru</span></div>
      </div>

      <!-- INFOGRAFIK PACE A: maksud pace + kereta vs larian (6.83 - 19.30) -->
      <div id="paceA" class="clip" data-start="6.83" data-duration="12.47" data-track-index="3">
        <div class="sc"><div class="card">
          <div class="top"><span class="badge">1</span><span class="ttl">PACE</span><span class="eq">= kelajuan larian</span></div>
          <div class="def">Pace = masa (minit) untuk lari sejauh 1KM</div>
          <div class="vs">
            <div class="col" id="vsCar">
              <div class="k">
                <svg viewBox="0 0 48 48"><path d="M8 30l4-11c1-3 3-4 6-4h12c3 0 5 1 6 4l4 11v8h-5v-4H13v4H8z" fill="#fff"/><circle cx="15" cy="30" r="3" fill="#111"/><circle cx="33" cy="30" r="3" fill="#111"/><path d="M14 21h20l-2-4H16z" fill="#111"/></svg>
                KERETA</div>
              <div class="v">SPEED <b>TINGGI</b><br>= LAGI LAJU</div>
            </div>
            <div class="mid" id="vsMid">VS</div>
            <div class="col hl" id="vsRun">
              <div class="k">
                <svg viewBox="0 0 48 48"><circle cx="29" cy="8" r="4.5" fill="#c6ff00"/><path d="M27 15l-8 4-4 8M27 15l-3 12 8 6 2 10M24 27l-6 7-8 1M27 15l6 7 7-1" fill="none" stroke="#c6ff00" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>
                LARIAN</div>
              <div class="v">PACE <b>KECIL</b><br>= LAGI LAJU</div>
            </div>
          </div>
        </div></div>
      </div>

      <!-- INFOGRAFIK PACE B: contoh pace 8 / 6 / 4 (19.30 - 35.22) -->
      <div id="paceB" class="clip" data-start="19.30" data-duration="15.92" data-track-index="4">
        <div class="sc"><div class="card tbl">
          <div class="hdr"><span>Contoh pace &middot; <em>masa untuk lari 1KM</em></span></div>
          <div class="row" id="r8"><div class="pc"><small>PACE</small>8</div>
            <div class="trk"><div class="bar" id="b8" style="width:100%;background:var(--orange)"><span id="t8">8 MINIT</span></div></div></div>
          <div class="row" id="r6"><div class="pc"><small>PACE</small>6</div>
            <div class="trk"><div class="bar" id="b6" style="width:75%;background:var(--yellow)"><span id="t6">6 MINIT</span></div></div></div>
          <div class="row" id="r4"><div class="pc"><small>PACE</small>4&#8595;</div>
            <div class="trk"><div class="bar" id="b4" style="width:50%;background:var(--neon)"><span>&#8804;4 MINIT</span></div>
              <div class="note" id="n4" style="left:54%"><span id="n4a" style="color:var(--neon)">LAJU GILA!</span><br><span id="n4b">LEVEL ATLET</span></div></div></div>
          <div class="foot" id="foot"><svg viewBox="0 0 24 24"><path d="M12 4v15M5 12l7 7 7-7" fill="none" stroke="#000" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>Pace lagi kecil = larian lagi laju</div>
        </div></div>
      </div>

      <!-- PILLS (scene tanpa infografik) -->
__PILLS__
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });

      // HOOK
      tl.fromTo("#hook .chip span", {opacity:0, y:-16}, {opacity:1, y:0, duration:0.25, ease:"back.out(2)"}, 0);
      tl.fromTo("#hook .h .l1", {opacity:0, scale:0.85}, {opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}, 0.05);
      tl.fromTo("#hook .h .l2", {opacity:0, scale:0.85}, {opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}, 0.2);
      tl.set("#hook .sub span", {opacity:0}, 0);
      tl.fromTo("#hook .sub span", {opacity:0, x:-40}, {opacity:1, x:0, duration:0.28, ease:"power3.out", immediateRender:false}, 4.01);

      // PACE A
      tl.fromTo("#paceA .card", {opacity:0, y:-24}, {opacity:1, y:0, duration:0.3, ease:"power3.out"}, 6.83);
      tl.set(["#vsCar","#vsMid","#vsRun"], {opacity:0}, 0);
      tl.set("#paceA .vs", {height:0, marginTop:0}, 0);
      tl.set("#paceA .vs", {height:184, marginTop:18}, 9.21);
      tl.fromTo("#vsCar", {opacity:0, x:-30}, {opacity:1, x:0, duration:0.3, ease:"power3.out", immediateRender:false}, 9.21);
      tl.fromTo("#vsMid", {opacity:0, scale:0.5}, {opacity:1, scale:1, duration:0.25, ease:"back.out(3)", immediateRender:false}, 13.22);
      tl.fromTo("#vsRun", {opacity:0, x:30}, {opacity:1, x:0, duration:0.3, ease:"power3.out", immediateRender:false}, 13.22);
      tl.fromTo("#vsRun .v b", {scale:1}, {scale:1.15, duration:0.15, yoyo:true, repeat:1, immediateRender:false}, 16.03);

      // PACE B (baris satu demi satu)
      tl.fromTo("#paceB .card", {opacity:0}, {opacity:1, duration:0.2}, 19.30);
      tl.set(["#r8","#r6","#r4","#t8","#t6","#n4a","#n4b","#foot"], {opacity:0}, 0);
      tl.set(["#r8","#r6","#r4"], {height:0, marginTop:0}, 0);
      tl.set("#foot", {height:0, marginTop:0}, 0);
      tl.set(["#b8","#b6","#b4"], {scaleX:0}, 0);
      tl.set("#r8", {height:82, marginTop:16}, 20.52);
      tl.fromTo("#r8", {opacity:0, y:-10}, {opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:false}, 20.52);
      tl.to("#b8", {scaleX:1, duration:0.5, ease:"power2.out"}, 20.52);
      tl.to("#t8", {opacity:1, duration:0.2}, 23.12);
      tl.set("#r6", {height:82, marginTop:16}, 26.99);
      tl.fromTo("#r6", {opacity:0, y:-10}, {opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:false}, 26.99);
      tl.to("#b6", {scaleX:1, duration:0.5, ease:"power2.out"}, 26.99);
      tl.to("#t6", {opacity:1, duration:0.2}, 28.83);
      tl.set("#r4", {height:82, marginTop:16}, 31.30);
      tl.fromTo("#r4", {opacity:0, y:-10}, {opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:false}, 31.30);
      tl.to("#b4", {scaleX:1, duration:0.4, ease:"power2.out"}, 31.30);
      tl.fromTo("#n4a", {opacity:0, x:-12}, {opacity:1, x:0, duration:0.22, immediateRender:false}, 33.08);
      tl.fromTo("#n4b", {opacity:0, x:-12}, {opacity:1, x:0, duration:0.22, immediateRender:false}, 33.3);
      tl.set("#foot", {height:52, marginTop:18}, 31.6);
      tl.fromTo("#foot", {opacity:0, y:-8}, {opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:false}, 31.6);

      // PILLS
      __PILLJS__

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def build():
    ph, pj = pills_html()
    html = (TEMPLATE.replace("__DUR__", f"{DUR}").replace("__PILLS__", ph).replace("__PILLJS__", pj))
    (ROOT / "index.html").write_text(html)
    edl = {"format": "C (video siap, overlay sahaja)", "duration": DUR,
           "overlays": [{"id": "hook", "start": 0, "end": 6.83},
                        {"id": "paceA", "start": 6.83, "end": 19.30},
                        {"id": "paceB", "start": 19.30, "end": 35.22}]
           + [{"id": f"pg{i}", "start": items[0][0], "end": end, "pills": [x[1] for x in items]} for i, (end, items) in enumerate(PILLS)]}
    (ROOT / "edit-decision-list.json").write_text(json.dumps(edl, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    build()
