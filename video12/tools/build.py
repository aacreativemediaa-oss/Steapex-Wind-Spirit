#!/usr/bin/env python3
"""video12 - Format C (video siap, overlay sahaja).

Hanya tambah: hook (chip + headline 2 baris + sub-headline), infografik PACE,
dan pills. Video & audio asal tidak diubah (tiada zoom/vignette/kilatan/bar,
tiada caption, tiada SFX).
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DUR = 58.6

ICON = {
    "ok": '<svg viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "no": '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>',
    "pin": '<svg viewBox="0 0 24 24"><path d="M12 22s7-7.2 7-12.5A7 7 0 0 0 5 9.5C5 14.8 12 22 12 22z" fill="currentColor"/><circle cx="12" cy="9.5" r="2.6" fill="#fff"/></svg>',
    "down": '<svg viewBox="0 0 24 24"><path d="M12 4v15M5 12l7 7 7-7" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

# Pills: kumpulan ikut ayat VO. Setiap pill: (masa muncul, teks, warna, ikon).
# Warna: g=hijau(manfaat) y=kuning(masa/harga/CTA) p=pink(kalori) r=merah(x/rugi) w=putih(sokongan)
# Pill pertama y=480, bertindan 552 & 624 bila ayat bersambung. Hilang bila ayat seterusnya bermula.
PILLS = [
    (10.69, [(7.09, "WALKWAY TENGAH VIRAL", "w", None),
             (9.29, "BARU DIBUKA UNTUK PUBLIC", "y", None)]),
    (17.09, [(10.69, "MASUK IKUT CHECKPOINT:", "w", None),
             (12.63, "SERI NEGARA", "w", "pin"),
             (15.34, "TAMAN BOTANI PERDANA", "w", "pin")]),
    (35.75, [(31.45, "YANG PALING PENTING", "w", None),
             (33.01, "PAKAI KASUT CUSHION SUPPORTIVE", "g", "ok")]),
    (38.27, [(35.75, "TUMIT TAK PEDIH NAK BRISKWALK", "g", "ok")]),
    (43.21, [(38.27, "CONTOH: STEAPEX WIND SPIRIT", "w", None),
             (40.27, "FOAM TAPAK PADAT", "g", "ok"),
             (42.00, "ADA SHOCK ABSORPTION", "g", "ok")]),
    (47.07, [(43.21, "BRISKWALK 5KM?", "w", None),
             (45.07, "TUMIT & LUTUT STEADY", "g", "ok")]),
    (52.12, [(47.07, "KAIN SANGAT BREATHABLE", "g", "ok"),
             (49.02, "CUACA PANAS PUN TAPAK KAKI SEJUK", "g", "ok")]),
    (55.33, [(52.12, "HUJUNG TAHUN: HARGA PALING MURAH", "y", None),
             (54.15, "RUGI TAK GRAB!", "r", "no")]),
    (DUR, [(55.33, "PILIH WARNA DI BEG KUNING", "y", "down"),
           (56.50, "SEBELUM SAIZ SOLD OUT!", "r", None)]),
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
      #hook .sub { position: absolute; top: 670px; left: 120px; right: 120px; text-align: center; }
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
      .foot { margin-top: 18px; display: flex; align-items: center; gap: 12px; font-family: var(--font-label); font-weight: 900; font-size: 24px;
                   color: #000; background: var(--neon); border-radius: 12px; padding: 0 16px; height: 52px; overflow: hidden; text-transform: uppercase; }
      .foot svg { width: 30px; height: 30px; flex: none; }

      #hook .ban { position: absolute; top: 590px; left: 120px; right: 120px; display: flex; justify-content: center; gap: 12px; }
      #hook .ban span { display: inline-flex; align-items: center; gap: 8px; background: var(--red); color: #fff; font-family: var(--font-label); font-weight: 900;
                        font-size: 30px; line-height: 1; padding: 11px 18px 10px; border-radius: 999px; border: 4px solid #000; box-shadow: 4px 4px 0 #000; text-transform: uppercase; }
      #hook .ban svg { width: 26px; height: 26px; }
      .pinb svg { width: 30px; height: 30px; }
      .km { display: flex; align-items: baseline; gap: 12px; margin-top: 16px; flex-wrap: wrap; }
      .km .y { color: var(--yellow); }
      .segs { display: flex; gap: 6px; margin-top: 12px; }
      .seg { flex: 1; height: 26px; border-radius: 6px; background: rgba(255,255,255,.15); overflow: hidden; }
      .seg i { display: block; height: 100%; width: 100%; background: var(--yellow); transform-origin: 0 50%; }
      .seglbl { margin-top: 8px; font-family: var(--font-label); font-weight: 900; font-size: 22px; color: var(--yellow); letter-spacing: .06em; }
      #tbl { margin-top: 18px; }
      .note { margin-top: 10px; font-family: var(--font-label); font-weight: 700; font-size: 20px; color: rgba(255,255,255,.75); }
      .foot.pk { background: var(--pink); color: #fff; }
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

      <!-- HOOK 0 - 7.09 -->
      <div id="hook" class="clip" data-start="0" data-duration="7.09" data-track-index="2">
        <div class="chip"><span class="lbl">Walkway Taman Botani Perdana</span></div>
        <div class="h display"><div class="l1">TAK BOLEH JOGGING</div><div class="l2">DEKAT WALKWAY NI!</div></div>
        <div class="ban"><span id="ban1">__NO__JOGGING</span><span id="ban2">__NO__BASIKAL</span><span id="ban3">__NO__SKATEBOARD</span></div>
        <div class="sub"><span>Hanya jalan &amp; briskwalk</span></div>
      </div>

      <!-- INFOGRAFIK JARAK & PACE (17.09 - 31.45) -->
      <div id="info" class="clip" data-start="17.09" data-duration="14.36" data-track-index="3">
        <div class="sc"><div class="card">
          <div class="top"><span class="badge pinb">__PIN__</span>
            <div><div class="def" style="margin-top:0">Jarak walkway (sehala)</div><div class="ttl" id="d626">626 METER</div></div></div>
          <div class="km" id="km"><span class="eq">BRISKWALK 5KM</span><span class="eq">=</span><span class="eq y" id="x8">ULANG-ALIK 8 KALI</span></div>
          <div class="segs" id="segs">__SEGS__</div>
          <div class="seglbl" id="seglbl">8 &times; 626M &asymp; 5KM</div>
          <div class="tbl" id="tbl">
            <div class="hdr"><span>Anggaran masa 5KM &middot; <em>ikut pace</em></span></div>
            <div class="row" id="r12"><div class="pc"><small>PACE</small>12</div>
              <div class="trk"><div class="bar" id="b12" style="width:100%;background:var(--yellow)">&plusmn;60 MINIT</div></div></div>
            <div class="row" id="r10"><div class="pc"><small>PACE</small>10</div>
              <div class="trk"><div class="bar" id="b10" style="width:83%;background:var(--neon)">&plusmn;50 MINIT</div></div></div>
            <div class="note">*Anggaran. Briskwalk &asymp; 4.8&ndash;6.4 km/j (AHA) = pace 9&ndash;12 min/km</div>
          </div>
          <div class="foot pk" id="foot"><svg viewBox="0 0 24 24"><path d="M12 2c1 4 5 5.5 5 11a5 5 0 0 1-10 0c0-2.5 1.2-4 2.5-5 .2 2 1 3 2 3.5C11 9 11 5 12 2z" fill="#fff"/></svg><span>Laluan mendaki = bakar kalori &amp; berpeluh!</span></div>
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
      tl.set(["#ban1","#ban2","#ban3","#hook .sub span"], {opacity:0}, 0);
      tl.fromTo("#ban1", {opacity:0, scale:0.7}, {opacity:1, scale:1, duration:0.22, ease:"back.out(2.5)", immediateRender:false}, 1.10);
      tl.fromTo("#ban2", {opacity:0, scale:0.7}, {opacity:1, scale:1, duration:0.22, ease:"back.out(2.5)", immediateRender:false}, 2.37);
      tl.fromTo("#ban3", {opacity:0, scale:0.7}, {opacity:1, scale:1, duration:0.22, ease:"back.out(2.5)", immediateRender:false}, 3.70);
      tl.fromTo("#hook .sub span", {opacity:0, x:-40}, {opacity:1, x:0, duration:0.28, ease:"power3.out", immediateRender:false}, 4.49);

      // INFOGRAFIK
      tl.fromTo("#info .card", {opacity:0, y:-24}, {opacity:1, y:0, duration:0.3, ease:"power3.out"}, 17.09);
      tl.set(["#d626","#km","#x8","#segs","#seglbl","#tbl","#r12","#r10","#foot"], {opacity:0}, 0);
      tl.set(["#km","#segs","#seglbl","#tbl","#foot"], {display:"none"}, 0);
      tl.set(".seg i", {scaleX:0}, 0);
      tl.set(["#b12","#b10"], {scaleX:0}, 0);
      tl.fromTo("#d626", {opacity:0, scale:0.8}, {opacity:1, scale:1, duration:0.25, ease:"back.out(2.5)", immediateRender:false}, 18.90);
      tl.set("#km", {display:"flex"}, 20.13);
      tl.fromTo("#km", {opacity:0, y:-10}, {opacity:1, y:0, duration:0.25, immediateRender:false}, 20.13);
      tl.set(["#segs","#seglbl"], {display:"flex"}, 22.23);
      tl.fromTo("#x8", {opacity:0, x:-14}, {opacity:1, x:0, duration:0.22, immediateRender:false}, 22.23);
      tl.to("#segs", {opacity:1, duration:0.15}, 22.23);
      tl.to(".seg i", {scaleX:1, duration:0.18, stagger:0.17, ease:"none"}, 22.5);
      tl.to("#seglbl", {opacity:1, duration:0.2}, 23.9);
      tl.set("#tbl", {display:"block"}, 24.43);
      tl.to("#tbl", {opacity:1, duration:0.2}, 24.43);
      tl.to("#r12", {opacity:1, duration:0.2}, 24.43);
      tl.to("#b12", {scaleX:1, duration:0.45, ease:"power2.out"}, 24.43);
      tl.to("#r10", {opacity:1, duration:0.2}, 25.2);
      tl.to("#b10", {scaleX:1, duration:0.45, ease:"power2.out"}, 25.2);
      tl.set("#foot", {display:"flex"}, 26.13);
      tl.fromTo("#foot", {opacity:0, y:-8}, {opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:false}, 26.13);
      tl.fromTo("#foot", {scale:1}, {scale:1.05, duration:0.15, yoyo:true, repeat:1, immediateRender:false}, 29.97);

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
    nosvg = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="#fff" stroke-width="3"/><path d="M6 18L18 6" stroke="#fff" stroke-width="3"/></svg>'
    segs = "".join('<div class="seg"><i></i></div>' for _ in range(8))
    html = (TEMPLATE.replace("__DUR__", f"{DUR}").replace("__PILLS__", ph).replace("__PILLJS__", pj)
            .replace("__NO__", nosvg).replace("__PIN__", ICON["pin"]).replace("__SEGS__", segs))
    (ROOT / "index.html").write_text(html)
    edl = {"format": "C (video siap, overlay sahaja)", "duration": DUR,
           "overlays": [{"id": "hook", "start": 0, "end": 7.09}, {"id": "info", "start": 17.09, "end": 31.45}]
           + [{"id": f"pg{i}", "start": items[0][0], "end": end, "pills": [x[1] for x in items]} for i, (end, items) in enumerate(PILLS)]}
    (ROOT / "edit-decision-list.json").write_text(json.dumps(edl, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    build()
