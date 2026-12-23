import json, os, re, html
d = json.load(open('beats.json')); S = d['site']; B = d['beats']; base = S['base']; e = html.escape
import base64
def cover(b):
    j = json.dumps({"bucket": "prod-bts-track", "key": "prod/track/artwork/TK" + b['tk'] + "/" + b['art'], "edits": {"resize": {"fit": "fill", "width": 400, "height": 400}, "toFormat": "webp"}}, separators=(',', ':'))
    return "https://cdn5.beatstars.com/" + base64.b64encode(j.encode()).decode()
for b in B: b['buy'] = ('https://www.beatstars.com/beat/' + b['slug'] + '-' + b['tk']) if b.get('ok') else ('https://www.beatstars.com/TK' + b['tk'])
# Artists cited by at least MIN_STYLE beats get their own "<artist> type beats" page
MIN_STYLE = 3
artists = lambda b: [a.strip() for a in b['refs'].split(' x ') if a.strip()]
slugify = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
STYLES = {}
for b in B:
    for a in artists(b): STYLES.setdefault(a, []).append(b)
REFS = sorted((a for a, l in STYLES.items() if len(l) > 1), key=lambda a: -len(STYLES[a]))  # artists named on the home page
STYLES = dict(sorted(((a, l) for a, l in STYLES.items() if len(l) >= MIN_STYLE), key=lambda x: -len(x[1])))
style_url = lambda a: f"{base}/styles/{slugify(a)}/"
beat_url = lambda b: f"{base}/beats/{b['slug']}/"
def tempo(b):
    m = re.search(r'\d+', b['bpm']); return int(m.group()) if m else 0
def related(b, n=4):
    """Closest beats: shared reference artists first, then same genre, then nearest tempo."""
    return sorted((o for o in B if o is not b), key=lambda o: (-len(set(artists(o)) & set(artists(b))), o['genre'] != b['genre'], abs(tempo(o) - tempo(b))))[:n]
def cards(beats):
    def one(b):
        img = f"<img src='{cover(b)}' alt='{e(b['title'], quote=True)} cover art' width='160' height='160' loading='lazy'>" if b.get('art') else ""
        info = " · ".join(x for x in [b['refs'] or b['genre'], f"{b['bpm']} BPM" if b['bpm'] else "", b['key']] if x)
        return f"<a class='beat' href='{beat_url(b)}'>{img}<span><b>{e(b['title'])}</b><br>{e(info)}</span></a>"
    return "<div class='grid'>" + "".join(one(b) for b in beats) + "</div>"
def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate((("Ghostpark", base + "/"),) + items)]}
CSS = "body{font:16px/1.6 system-ui,sans-serif;max-width:860px;margin:0 auto;padding:24px;background:#0e0e10;color:#eee}a{color:#ff6b57}.logo{max-width:320px;height:auto;filter:invert(1);mix-blend-mode:screen}h1,h2{line-height:1.2}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:8px;text-align:left}.btn{display:inline-block;background:#ff6b57;color:#000;padding:10px 18px;border-radius:6px;text-decoration:none;font-weight:700}.card{border:1px solid #333;border-radius:8px;padding:14px;margin:12px 0}img{max-width:100%}iframe{width:100%;max-width:560px;height:auto;aspect-ratio:16/9;border:0}.scroll{overflow-x:auto}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px}.beat{color:#eee;text-decoration:none;font-size:14px}.beat img{display:block;width:100%;height:auto;border-radius:6px;margin-bottom:6px}"
lic = lambda: "".join(f"<tr><td>{e(n)}</td><td>{e(f)}</td><td>\x24{p}</td></tr>" for n, f, p in S['licenses'])
def page(t, desc, url, body, ld, image=None):
    image = image or f"{base}/assets/logo.png"
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{e(t)}</title>"
            f"<meta name='description' content='{e(desc)}'><link rel='canonical' href='{url}'><meta property='og:title' content='{e(t)}'><meta property='og:description' content='{e(desc)}'><meta property='og:type' content='website'><meta property='og:url' content='{url}'><meta property='og:image' content='{image}'><meta name='twitter:card' content='summary'><link rel='icon' href='{base}/assets/logo.png'>"
            f"<style>{CSS}</style><script type='application/ld+json'>{json.dumps(ld)}</script></head><body><p><a href='{base}/'><img class='logo' src='{base}/assets/logo.png' alt='Ghostpark logo' width='320'></a></p><p><a href='{base}/'>Home</a> · <a href='{S['store']}'>BeatStars store</a></p>{body}<hr>"
            f"<p>Producer: Ghostpark (Ghostpark Records), France. <a href='{S['youtube']}'>YouTube</a> · <a href='{S['instagram']}'>Instagram @ghxstprk</a></p></body></html>")
def w(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); open(path, 'w').write(text)
for b in B:
    url = f"{base}/beats/{b['slug']}/"
    style = f"{b['refs']} Type Beat " if b['refs'] else ""
    t = f"{style}\"{b['title']}\" – {b['genre'].title()} Instrumental" if b['refs'] else f"\"{b['title']}\" – {b['genre'].title()} Instrumental"
    desc = f"{b['title']}: {b['genre']} instrumental" + (f" in the style of {b['refs']}" if b['refs'] else "") + "."
    if b['mood']: desc += f" Mood: {b['mood']}."
    if b['bpm']: desc += f" {b['bpm']} BPM."
    if b['key']: desc += f" Key: {b['key']}."
    desc += " Licenses from $19, free tagged MP3 for non-profit use."
    sp = ([("Reference artists", b['refs'])] if b['refs'] else []) + [("Genre", b['genre'])] + ([("Mood", b['mood'])] if b['mood'] else []) + ([("BPM", b['bpm'])] if b['bpm'] else []) + ([("Key", b['key'])] if b['key'] else []) + [("Format", "Instrumental, WAV/MP3, stems with Premium")]
    rows = "".join(f"<tr><th>{k}</th><td>{e(v)}</td></tr>" for k, v in sp)
    vid = f"<h2>Listen</h2><p><iframe width='560' height='315' src='https://www.youtube.com/embed/{b['yt']}' title='{e(b['title'])}' loading='lazy' allowfullscreen></iframe></p>" if b.get('yt') else ""
    img = f"<p><img src='{cover(b)}' alt='{e(b['title'])} {e(b['genre'])} instrumental cover art' width='300' height='300'></p>" if b.get('art') else ""
    body = (f"<h1>{e(t)}</h1>{img}<p>{e(desc)}</p><p><a class='btn' href='{b['buy']}'>License this beat on BeatStars</a></p><table>{rows}</table>"
            f"<h2>Licenses</h2><table><tr><th>License</th><th>Files</th><th>Price</th></tr>{lic()}</table><p>Free tagged MP3 for non-profit use. Bulk deal: buy 2, get 1 free.</p>{vid}"
            "<h2>FAQ</h2><p><b>Is this beat for sale?</b> Yes, licenses start at $19 on BeatStars.</p><p><b>Can I use it for free?</b> A free tagged MP3 is available for non-profit use; commercial use needs a paid license.</p>"
            "<p><b>Who is it for?</b> Vocalists and bands who need an instrumental to record on.</p>"
            "<h2>Similar beats</h2>" + cards(related(b)) + "<p>" + "".join(f"<a href='{style_url(a)}'>{e(a)} type beats</a> · " for a in artists(b) if a in STYLES) + f"<a href='{base}/'>All beats</a></p>")
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": f"{b['title']} – {b['genre']} instrumental", "description": desc, "brand": {"@type": "Brand", "name": "Ghostpark"}, "url": url,
           "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": "19", "highPrice": "349", "offerCount": len(S['licenses']), "url": b['buy'], "availability": "https://schema.org/InStock"}}, crumbs((b['title'], url))]
    if b.get('art'): ld[0]["image"] = cover(b)
    w(f"beats/{b['slug']}/index.html", page(t, desc, url, body, ld, cover(b) if b.get('art') else None))
for a, beats in STYLES.items():
    url = style_url(a)
    bpms = sorted(tempo(b) for b in beats if tempo(b))
    others = sorted({o for b in beats for o in artists(b) if o != a})
    t = f"{a} Type Beats – {len(beats)} Metalcore Instrumentals | Ghostpark"
    desc = f"{len(beats)} {a} type beats by Ghostpark, from {bpms[0]} to {bpms[-1]} BPM. Instrumentals for singers and bands, licenses from $19, free tagged MP3 for non-profit use."
    body = (f"<h1>{e(a)} type beats</h1><p>{e(desc)}</p>" + (f"<p>Also inspired by {e(', '.join(others))}.</p>" if others else "") + cards(beats)
            + f"<h2>Licenses</h2><table><tr><th>License</th><th>Files</th><th>Price</th></tr>{lic()}</table><p>These are original instrumentals inspired by the style of {e(a)}. Ghostpark is not affiliated with the artist.</p>"
            "<h2>Other styles</h2><p>" + "".join(f"<a href='{style_url(o)}'>{e(o)} type beats</a> · " for o in STYLES if o != a) + f"<a href='{base}/'>All beats</a></p>")
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": beat_url(b), "name": b['title']} for i, b in enumerate(beats)]}, crumbs((f"{a} type beats", url))]
    w(f"styles/{slugify(a)}/index.html", page(t, desc, url, body, ld, next((cover(b) for b in beats if b.get('art')), None)))
rows = "".join(f"<tr><td><a href='{base}/beats/{b['slug']}/'>{e(b['title'])}</a></td><td>{e(b['refs'] or b['genre'])}</td><td>{e(b['bpm'] or '-')}</td><td>{e(b['key'] or '-')}</td><td><a href='{b['buy']}'>Buy</a></td></tr>" for b in B)
desc = "Metalcore, post-hardcore and alternative rock type beats by Ghostpark. Instrumentals for singers and bands, licenses from $19, free tagged MP3 for non-profit use."
style_links = " · ".join(f"<a href='{style_url(a)}'>{e(a)} type beats</a> ({len(l)})" for a, l in STYLES.items())
body = (f"<h1>Metalcore type beats for singers and bands</h1><p>{e(desc)} Style references: {e(', '.join(REFS))}.</p>"
        f"<p><a class='btn' href='{S['store']}'>Browse all beats on BeatStars</a></p><h2>Browse by style</h2><p>{style_links}</p><h2>Beat catalog ({len(B)} beats)</h2><div class='scroll'><table><tr><th>Beat</th><th>Style</th><th>BPM</th><th>Key</th><th></th></tr>{rows}</table></div>"
        f"<h2>Licenses</h2><table><tr><th>License</th><th>Files</th><th>Price</th></tr>{lic()}</table><p>Free tagged MP3 downloads for previews. Bulk deal: buy 2, get 1 free. Custom songs, mixing and mastering available.</p>"
        "<h2>FAQ</h2><div class='card'><b>Where can I find a metalcore beat?</b> Ghostpark publishes modern metalcore instrumentals with instant download on BeatStars.</div>"
        "<div class='card'><b>How much does a metalcore beat cost?</b> From $19 (Starter MP3) to $349 (Exclusive).</div><div class='card'><b>Can I get a beat for free?</b> A free tagged MP3 is available for non-profit use.</div>")
ld = [{"@context": "https://schema.org", "@type": "Person", "name": "Ghostpark", "jobTitle": "Metalcore music producer", "url": base + "/", "sameAs": [S['store'], S['youtube'], S['instagram']]},
      {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{base}/beats/{b['slug']}/", "name": b['title']} for i, b in enumerate(B)]},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": "Where can I find a metalcore beat?", "acceptedAnswer": {"@type": "Answer", "text": "Ghostpark publishes modern metalcore instrumentals with instant download on BeatStars."}},
        {"@type": "Question", "name": "How much does a metalcore beat cost?", "acceptedAnswer": {"@type": "Answer", "text": "From $19 (Starter MP3) to $349 (Exclusive)."}}]}]
w('index.html', page("Metalcore Type Beats – Bad Omens, BMTH, Architects | Ghostpark", desc, base + "/", body, ld))
w('robots.txt', f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
w('sitemap.xml', "<?xml version='1.0' encoding='UTF-8'?><urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>" + "".join(f"<url><loc>{u}</loc></url>" for u in [base + "/"] + [style_url(a) for a in STYLES] + [f"{base}/beats/{b['slug']}/" for b in B]) + "</urlset>")
def line(b):
    x = [b['genre']] + ([b['mood']] if b['mood'] else []) + ([f"{b['bpm']} BPM"] if b['bpm'] else []) + ([b['key']] if b['key'] else [])
    return f"- [{b['title']}" + (f" ({b['refs']})" if b['refs'] else "") + f"]({base}/beats/{b['slug']}/): " + ", ".join(x) + f". Buy: {b['buy']}\n"
w('llms.txt', "# Ghostpark\n> French metal producer. Modern metalcore, post-hardcore and alternative rock instrumentals (type beats) for singers and bands. Licenses from $19, free tagged MP3 for non-profit use.\n\n## Beats\n" + "".join(line(b) for b in B)
  + "\n## Styles\n" + "".join(f"- [{a} type beats]({style_url(a)}): {len(l)} beats\n" for a, l in STYLES.items())
  + "\n## Licenses (USD)\n" + "".join(f"- {n}: {f}, \x24{p}\n" for n, f, p in S['licenses']) + f"\n## Links\n- Store: {S['store']}\n- YouTube: {S['youtube']}\n- Instagram: {S['instagram']}\n")
w('catalog.json', json.dumps({"producer": "Ghostpark", "store": S['store'], "licenses": [{"name": n, "files": f, "price_usd": int(p)} for n, f, p in S['licenses']], "beats": B}, indent=1))
print(len(B), 'beats and', len(STYLES), 'style pages built')
