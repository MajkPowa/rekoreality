"""Rebuild the silent 40 s explainer with local assets, Chromium and ffmpeg.

Run python dev/pribeh.py --preview to inspect keyframes in tmp/film, or
python dev/pribeh.py to render the H.264 file. Requires Playwright for Python
with Chromium, plus ffmpeg on PATH. No web server or remote assets are used.
"""
import base64
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'tmp/film'
WORK.mkdir(exist_ok=True, parents=True)
FPS = 25
SECONDS = 40
PAGE = """<!doctype html>
<html lang="cs"><meta charset="utf-8">
<link rel="stylesheet" href="../../assets/css/site.css">
<canvas width="1440" height="810"></canvas>
<script>
const canvas = document.querySelector("canvas");
const c = canvas.getContext("2d", {alpha:false});
const W = canvas.width, H = canvas.height, pad = 82, mid = W/2, panel = 734;
const css = key => getComputedStyle(document.documentElement).getPropertyValue('--' + key).trim();
const ink = css('ink'), sun = css('sun'), paper = css('paper');
const white = '#ffffff';
const photos = {};
const model = "MODELOVÝ PŘÍKLAD";
const headings = ['MODELOVÝ PŘÍBĚH', 'POSOUZENÍ', 'OPRAVY', 'PROMĚNA',
                  'VYPOŘÁDÁNÍ', 'ROZDĚLENÍ PŘÍRŮSTKU', 'VÝSLEDEK', 'NIŽŠÍ PRODEJNÍ CENA'];
const ready = Promise.all([
  ...Object.entries(window.photoData).map(async ([name,encoded]) => {
    const img = new Image();
    img.src = 'data:image/webp;base64,'+encoded;
    await img.decode();
    photos[name] = img;
  }),
  ...['450 45px "DM Sans"', '600 72px "DM Sans"']
    .map(font => document.fonts.load(font, 'Příběh Žluťoučký kůň 1 234 500 Kč').then(faces=>{
      if (faces.length < 2) throw Error('Missing local Czech font ' + font);
    })),
]);
function rect(x,y,w,h,fill) {
  c.fillStyle = fill;
  c.fillRect(x,y,w,h);
}
function clip(x,y,w,h,draw) {
  c.save();
  c.beginPath();
  c.rect(x,y,w,h);
  c.clip();
  draw();
  c.restore();
}
function photo(key,x=0,w=W,fx=.5,fy=.5) {
  const src = photos[key];
  const scale = Math.max(w/src.naturalWidth, H/src.naturalHeight);
  const sw = w/scale, sh = H/scale;
  c.imageSmoothingQuality = 'high';
  c.drawImage(src,(src.naturalWidth-sw)*fx,(src.naturalHeight-sh)*fy,sw,sh,x,0,w,H);
}
function shade() {
  const g = c.createRadialGradient(mid,H/2,0,mid,H/2,W*.58);
  g.addColorStop(0,'rgba(12,21,23,.84)');
  g.addColorStop(.58,'rgba(12,21,23,.71)');
  g.addColorStop(1,'rgba(12,21,23,.28)');
  rect(0,0,W,H,g);
}
const clamp = t => Math.max(0,Math.min(1,t));
const out = t => 1-(1-clamp(t))**3;
const glide = t => clamp(t)**2*(3-2*clamp(t));
function enter(t,delay,draw) {
  const p = out((t-delay)/.48);
  if(p <= 0) return;
  c.save();
  c.globalAlpha *= p;
  c.translate(0,24*(1-p));
  draw();
  c.restore();
}
function type(s,x,y,size,color=ink,weight=580,align='center',tracking=-.045,max=W-2*pad) {
  c.font = weight+' '+size+'px "DM Sans"';
  c.letterSpacing = (tracking*size)+'px';
  c.fillStyle = color;
  c.textAlign = align;
  const {width:w, actualBoundingBoxLeft:left, actualBoundingBoxRight:right} = c.measureText(s);
  if(w > max+1) throw Error('Too wide: '+s+' ('+Math.round(w)+' > '+max+')');
  if(x-left<0 || x+right>W) throw Error('Off canvas: '+s);
  c.fillText(s,x,y);
  return w;
}
function label(i,color=ink,x=mid,line=sun) {
  const copy = [4,5].includes(i) ? model+'  /  '+headings[i] : headings[i];
  const w = type(copy,x,99,27,color,710,'center',.081);
  rect(x-w/2-76,87,52,6,line);
  rect(x+w/2+24,87,52,6,line);
}
// Reveal the actual amounts a group at a time without displaying fictitious intermediate values.
function money(t,s,x,y,size,color,weight=640,tracking=-.058,max=W-2*pad) {
  c.font = weight+' '+size+'px "DM Sans"';
  c.letterSpacing = (tracking*size)+'px';
  const full = c.measureText(s).width;
  if(full > max) throw Error('Amount too wide: '+s+' ('+Math.round(full)+' > '+max+')');
  const parts = s.split(' ');
  clip(0,y-size*.96,W,size*1.17,()=>{
    parts.forEach((group,i)=>{
      const start = full - c.measureText(parts.slice(i).join(' ')).width;
      const p = out((t-i*.08)/.56);
      type(group,x-full/2+start,y+size*(1-p)*1.23,size,color,weight,'left',tracking);
    });
  });
}
function rule(t,light=false) {
  const width = 575*out((t-.36)/.64);
  rect((panel-width)/2,440,width,2,light?'#657274':'#b8bfbb');
}
function opening(t) {
  photo('klice',0,W,.5,.75);
  shade();
  label(0,white);
  type("Dům",mid,290,136,white,640);
  enter(t,0,()=>type("po rodičích",mid,429,136,sun,640));
  enter(t,.40,()=>{
    type("Sourozenci řeší, jestli ho",mid,565,54,white,480,'center',-.03);
    type("před prodejem opravit.",mid,629,54,white,480,'center',-.03);
  });
}
function estimate(t) {
  rect(0,0,W,H,paper);
  photo("posouzeni",panel,W-panel,.58);
  const x = panel/2;
  label(1,ink,x);
  enter(t,0,()=>type("Původní odhad",x,261,66,ink,530,'center',-.04,595));
  money(t-.16,"3 800 000 Kč",x,382,98,ink,640,-.06,606);
  rule(t);
  enter(t,.64,()=>{
    type("Sourozenci schválí",x,542,51,ink,490,'center',-.033,600);
    type("rozsah prací i rozpočet.",x,605,51,ink,490,'center',-.033,600);
  });
}
function renovation(t) {
  rect(0,0,W,H,ink);
  photo("remeslo",panel,W-panel,.59);
  const x = panel/2;
  label(2,white,x);
  enter(t,0,()=>{
    type("REKO opravy zajistí",x,203,62,white,570,'center',-.045,600);
    type("a předem zaplatí.",x,273,62,white,570,'center',-.045,600);
  });
  money(t-.16,"900 000 Kč",x,388,100,sun,640,-.058,606);
  rule(t,true);
  enter(t,.64,()=>{
    type("Dům zůstává sourozencům.",x,529,45,white,470,'center',-.03,610);
    type("Investici zajišťuje zástavní",x,585,45,white,470,'center',-.03,610);
    type("právo k domu.",x,641,45,white,470,'center',-.03,610);
  });
}
function reveal(t) {
  const edge = 510;
  const split = Math.round(edge+(W-edge)*glide((t-.64)/1.92));
  rect(0,0,W,H,sun);
  photo('dum-pred',edge,W-edge);
  clip(edge,0,split-edge,H,()=>photo('dum-po',edge,W-edge));
  if(split>edge && split<W) rect(split-3,0,6,H,sun);
  const x = edge/2;
  label(3,ink,x,ink);
  if(t < 1.52){
    c.save();
    c.globalAlpha = 1-glide((t-1.20)/.32);
    type("Odhad před",x,320,63,ink,530,'center',-.046,404);
    type("opravou",x,391,63,ink,530);
    type("3,8 mil. Kč",x,517,83,ink,660,'center',-.057,408);
    c.restore();
  } else {
    enter(t,1.52,()=>{
      type("Prodej po",x,320,63,ink,530);
      type("opravě",x,391,63,ink,530);
    });
    money(t-1.68,"6 mil. Kč",x,517,83,ink,660,-.057,408);
  }
  type(model,x,665,25,ink,640,'center',.065);
}
function balance(t) {
  rect(0,0,W,H,paper);
  label(4);
  const rows = [
    ["Prodejní cena","6 000 000 Kč"],
    ["Vrácení investice REKO","− 900 000 Kč"],
    ["Náklady prodeje (3,7 %)","− 222 000 Kč"],
    ["Původní hodnota domu","− 3 800 000 Kč"]
  ];
  rows.forEach(([key,value],i)=>{
    const y=216+i*93;
    enter(t,i*.08,()=>{
      type(key,pad,y,51,ink,490,'left',-.032);
      type(value,W-pad,y,53,ink,590,'right',-.032);
      if(i<3) rect(pad,y+27,W-2*pad,2,'#d3d8d5');
    });
  });
  enter(t,.80,()=>{
    rect(pad-26,552,W-2*pad+52,124,sun);
    type("K rozdělení",pad,637,64,ink,550,'left');
    type("1 078 000 Kč",W-pad,638,72,ink,660,'right',-.044);
  });
}
function allocation(t) {
  rect(0,0,W,H,ink);
  label(5,white);
  type("1 078 000 Kč",mid,241,88,white,620);
  const w = W-pad*2;
  rect(pad,308,w,19,'#758183');
  rect(pad,308,w*.6*out(t/.88),19,sun);
  rect(pad+w*.6,308,w*.4*out((t-.24)/.72),19,white);
  rect(pad+w*.6-4,308,8,19,ink);
  const left = pad+w*.3, right = pad+w*.8;
  enter(t,.24,()=>type("60 % sourozencům",left,435,51,white,470,'center',-.03));
  enter(t,.32,()=>type("40 % pro REKO",right,435,51,white,470,'center',-.03));
  money(t-.32,"646 800 Kč",left,534,83,sun,640,-.058,w*.6);
  money(t-.40,"431 200 Kč",right,534,83,white,640,-.058,w*.4);
  enter(t,.96,()=>type("Odměna REKO vzniká jen při kladném rozdílu.",mid,659,48,white,470,'center',-.026));
}
function result(t) {
  photo("interier");
  shade();
  label(6,white);
  enter(t,0,()=>type("Sourozencům zůstane",mid,266,77,white,530));
  money(t-.16,"4 446 800 Kč",mid,446,150,sun);
  enter(t,.72,()=>{
    type("3 800 000 Kč + 646 800 Kč",mid,564,54,white,560,'center',-.018);
    type("Před odečtením daní a hypotéky.",mid,637,46,white,440,'center',-.017);
  });
}
function risk(t) {
  photo("rozpocet");
  shade();
  label(7,white);
  enter(t,0,()=>{
    type("Při prodeji za 4 800 000 Kč",mid,207,66,white,540);
    type("by sourozencům zbylo",mid,282,66,white,540);
  });
  money(t-.16,"3 722 400 Kč",mid,446,150,sun);
  enter(t,.80,()=>{
    type("I bez odměny REKO je to o 77 600 Kč",mid,564,51,white,490,'center',-.024);
    type("méně než původní odhad.",mid,628,51,white,490,'center',-.024);
  });
}
const chapters = [
  // first frame, last local frame with motion, renderer
  [0,25,opening], [96,32,estimate], [208,32,renovation], [360,66,reveal],
  [460,34,balance], [620,39,allocation], [730,32,result], [845,34,risk]
];
let previous;
window.frame = async (frame,preview)=>{
  await ready;
  const [start,last,draw] = chapters.findLast(([at])=>frame>=at);
  const local = Math.min(frame-start,last);
  if (previous===start+local) return null;
  draw(local/25);
  previous = start+local;
  return canvas.toDataURL('image/jpeg',preview ? .91 : .985).split(',')[1];
};
</script></html>"""


def main(preview):
    import json
    names = ['klice', 'posouzeni', 'remeslo', 'dum-pred', 'dum-po', 'interier', 'rozpocet']
    images = {
        name: base64.b64encode((ROOT / f'assets/media/{name}.webp').read_bytes()).decode('ascii')
        for name in names
    }
    source = WORK / 'pribeh.html'
    source.write_text(PAGE, encoding='utf-8')
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=True)
        page.add_init_script('window.photoData = ' + json.dumps(images))
        page.goto(source.as_uri())
        if preview:
            for f in [58, 155, 275, 389, 446, 521, 686, 778, 950]:
                data = page.evaluate('f => frame(f, true)', f)
                (WORK / f'frame-{f:03d}.jpg').write_bytes(base64.b64decode(data))
        else:
            out = WORK / 'pribeh.mp4'
            cmd = [
                'ffmpeg', '-y', '-hide_banner', '-loglevel', 'error',
                '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                '-an', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:v', 'libx264', '-threads', '4', '-crf', '19', '-preset', 'medium',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)
            ]
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
                for f in range(FPS*SECONDS):
                    data = page.evaluate('f => frame(f, false)', f)
                    if data is not None:
                        frame_bytes = base64.b64decode(data)
                    encoder.stdin.write(frame_bytes)
            if encoder.returncode:
                raise RuntimeError(f'ffmpeg exited with {encoder.returncode}')
            out.replace(ROOT / 'assets/media/pribeh.mp4')
        browser.close()


if __name__ == '__main__':
    main('--preview' in sys.argv)
