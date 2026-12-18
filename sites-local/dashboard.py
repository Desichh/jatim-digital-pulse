"""Buka antarmuka HTML Jatim Digital Pulse dengan Streamlit.

Simpan di sites-local/dashboard.py, sejajar dengan folder dist.
Dari root repositori: python -m streamlit run sites-local/dashboard.py
"""
from base64 import b64encode
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DIST = HERE / "dist" if (HERE / "dist" / "index.html").is_file() else HERE / "sites-local" / "dist"


def dashboard_html(folder: Path = DIST) -> str:
    """Kemas aset lokal tepercaya di dalam iframe, tanpa mengubah file asli."""
    def read(name: str) -> str:
        return (folder / name).read_text(encoding="utf-8-sig")

    html = read("index.html")
    # Pertahankan urutan CSS Leaflet dan aturan tampilan dashboard.
    for name in ("leaflet.css", "style.css"):
        pattern = rf"""<link\b[^>]*\bhref=["'](?:\./)?{re.escape(name)}(?:\?[^"']*)?["'][^>]*>"""
        style = read(name)
        html, n = re.subn(pattern, lambda m: f"<style>\n{style}\n</style>", html, flags=re.I)
        if not n:
            raise ValueError(f"Tautan {name} tidak ditemukan di dist/index.html.")

    scripts = []
    for name in ("leaflet.js", "plotly.js", "app.js"):
        pattern = rf"""<script\b[^>]*\bsrc=["'](?:\./)?{re.escape(name)}(?:\?[^"']*)?["'][^>]*>\s*</script\s*>"""
        html, n = re.subn(pattern, "", html, flags=re.I)
        if not n:
            raise ValueError(f"Tautan {name} tidak ditemukan di dist/index.html.")
        scripts.append(read(name))

    # app.js memakai fetch(path). Batasi pemetaan berkas ke lingkup app.js
    # supaya pustaka lain tetap menggunakan fetch bawaan browser.
    files = {}
    for name in ("data.json", "jatim.geojson", "indonesia.geojson"):
        raw = read(name)
        json.loads(raw)
        files[name] = raw
    svg = b64encode((folder / "indonesia-locator.svg").read_bytes()).decode("ascii")
    app = scripts[-1].replace("indonesia-locator.svg", "data:image/svg+xml;base64," + svg)
    scripts[-1] = (
        "((files) => {\n"
        "  const fetch = async (url, options) => {\n"
        "    const key = String(url).replace(/^\\.\\//, '').split('?')[0];\n"
        "    if (Object.prototype.hasOwnProperty.call(files, key)) {\n"
        "      return new Response(files[key], {headers:{'Content-Type':'application/json'}});\n"
        "    }\n"
        "    return window.fetch(url, options);\n"
        "  };\n"
        "  (function(){\n" + app + "\n  })();\n"
        "})(" + json.dumps(files, ensure_ascii=False).replace("<", r"\u003c") + ");"
    )
    # Dalam srcdoc, href="#..." akan mengikuti URL induk jika tidak ditangani.
    # Biarkan kontrol Leaflet, tautan eksternal, dan unduhan bekerja seperti biasa.
    tags = ['''<script>
document.addEventListener("click", (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (!link || event.defaultPrevented || !link.hash) return;
    event.preventDefault();
    window.location.hash = link.hash;
});
</script>''']
    # Jalankan skrip setelah elemen <body> tersedia, seperti atribut defer.
    for src in scripts:
        safe = re.sub(r"</script", lambda m: r"<\/" + m[0][2:], src, flags=re.I)
        tags.append("<script>\n" + safe + "\n</script>")
    if "</body>" not in html:
        raise ValueError("Tag penutup </body> tidak ditemukan di dist/index.html.")
    return html.replace("</body>", "\n".join(tags) + "\n</body>", 1)


def main():
    import streamlit as st

    st.set_page_config(page_title="Jatim Digital Pulse", page_icon="📊", layout="wide")
    try:
        html = dashboard_html()
    except FileNotFoundError as error:
        st.error(f"Berkas {Path(error.filename).name} belum ditemukan. "
                 "Pastikan folder dist lengkap dan sejajar dengan dashboard.py di GitHub.")
        return
    except (ValueError, OSError) as error:
        st.error(f"Dashboard belum bisa dimuat. {error}")
        return
    if hasattr(st, "iframe"):
        st.iframe(html, height=900)
    else:
        from streamlit.components.v1 import html as iframe_html
        iframe_html(html, height=900, scrolling=True)


if __name__ == "__main__":
    main()
