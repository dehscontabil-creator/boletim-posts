"""Gera a arte do post de Instagram (1080x1350) do Boletim da Reforma Tributária.

Uso:
    python3 render_post.py conteudo.json marca saida.png

marca: "hassan" ou "dehs"
conteudo.json:
{
  "data": "8 de dezembro de 2026",
  "chamada": "Prazos da semana",          # título grande
  "resumo": "Texto curto de 1-2 frases.",
  "itens": [ {"tag": "15 dez", "texto": "...", "urgente": true}, ... ]  # até 5
}
"""
import base64, html, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).parent

MARCAS = {
    "hassan": {
        "nome": "HASSAN CONTÁBIL",
        "logo": BASE / "assets" / "logo-hassan.jpg",
        "fundo": "#243341", "fundo2": "#1a2631", "destaque": "#c9a24a",
        "texto": "#ffffff", "suave": "#c3ced9", "cartao": "#ffffff",
        "cartao_txt": "#243341", "urgente": "#b42318",
        "titulo_font": "Georgia, 'DejaVu Serif', serif",
        "contato": "contabil@hassancontabil.com.br",
        "estilo": "classico",
    },
    "dehs": {
        "nome": "DEHS CONTÁBIL",
        "logo": BASE / "assets" / "logo-dehs-claro-letras.png",
        "slogan": "SOLUÇÕES CONTÁBEIS",  # substitui o "Soluções Comerciais" da logo original
        "logo_solto": True,  # logo direto sobre o fundo, sem caixa branca
        # O logo estilizado tem o E "grudado" no D e, no celular, parece "DHS".
        # Por isso o nome vai escrito em letras normais, legível em qualquer tela.
        "logo_texto": "DEHS",
        "fundo": "#06293f", "fundo2": "#041d2e", "destaque": "#c7d7ee",
        "texto": "#ffffff", "suave": "#c9d3de", "cartao": "#ffffff",
        "cartao_txt": "#314256", "urgente": "#b42318",
        "titulo_font": "Montserrat, Inter, sans-serif",
        "contato": "Mato Grosso do Sul",
        "estilo": "moderno",
        "padrao": True,  # textura em losango da papelaria
    },
}


def logo_html(m):
    if m.get("logo_texto"):
        slogan = m.get("slogan", "")
        letras = "".join(f"<span>{html.escape(ch) if ch != ' ' else '&nbsp;'}</span>" for ch in slogan)
        return (f'<div class="logo-solto"><div class="logo-nome">{html.escape(m["logo_texto"])}</div>'
                f'<div class="slogan">{letras}</div></div>')
    p = Path(m["logo"])
    if p.exists():
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        b64 = base64.b64encode(p.read_bytes()).decode()
        if m.get("logo_solto"):
            slogan = m.get("slogan", "")
            letras = "".join(f"<span>{html.escape(ch) if ch != ' ' else '&nbsp;'}</span>" for ch in slogan)
            return (f'<div class="logo-solto"><img src="data:{mime};base64,{b64}">'
                    f'<div class="slogan">{letras}</div></div>')
        return f'<div class="logo"><img src="data:{mime};base64,{b64}"></div>'
    return f'<div class="logo logo-txt">{html.escape(m["nome"])}</div>'


def montar(c, m):
    esc = html.escape
    itens = "".join(
        f'<div class="item{" urg" if i.get("urgente") else ""}">'
        f'<div class="tag">{esc(i["tag"])}</div><div class="it">{esc(i["texto"])}</div></div>'
        for i in c["itens"][:5]
    )
    moderno = m["estilo"] == "moderno"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;font-family:Inter,'DejaVu Sans',sans-serif;
 background:{m['fundo']};color:{m['texto']};position:relative;overflow:hidden}}
.bg{{position:absolute;inset:0;background:
 {'repeating-linear-gradient(45deg, rgba(255,255,255,.045) 0 2px, transparent 2px 46px), repeating-linear-gradient(-45deg, rgba(255,255,255,.045) 0 2px, transparent 2px 46px),' if m.get('padrao') else ''}
 linear-gradient(160deg,{m['fundo']} 0%,{m['fundo2']} 100%)}}
.wrap{{position:relative;padding:60px 72px 56px;height:100%;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.logo{{background:#fff;border-radius:{'40px' if moderno else '10px'};padding:14px 26px;display:flex;align-items:center}}
.logo img{{height:60px;display:block}}
.logo-solto{{display:inline-flex;flex-direction:column;align-items:stretch}}
.logo-solto img{{height:118px;display:block}}
.logo-nome{{font:800 104px/0.95 Montserrat,Inter,sans-serif;letter-spacing:10px;margin-right:-10px;color:#d1d2d4}}
.slogan{{display:flex;justify-content:space-between;margin-top:9px;font:400 16px Inter,sans-serif;color:#d1d2d4}}
.logo-txt{{color:{m['cartao_txt']};font:800 30px Montserrat,Inter,sans-serif;letter-spacing:3px}}
.data{{font-size:26px;color:{m['suave']};font-weight:600}}
.kicker{{margin-top:44px;font-size:26px;font-weight:700;letter-spacing:4px;color:{m['destaque']};text-transform:uppercase}}
.titulo{{margin-top:12px;font:{'800' if moderno else '700'} 72px/1.05 {m['titulo_font']}}}
.barra{{width:120px;height:8px;background:{m['destaque']};margin:26px 0 24px;border-radius:4px}}
.resumo{{font-size:31px;line-height:1.4;color:{m['suave']}}}
.lista{{margin-top:36px;display:flex;flex-direction:column;gap:14px}}
.item{{display:flex;align-items:center;gap:26px;background:{m['cartao']};border-radius:{'22px' if moderno else '12px'};padding:17px 26px}}
.tag{{flex:0 0 150px;text-align:center;font:800 30px Inter,sans-serif;color:#fff;background:{m['cartao_txt']};border-radius:10px;padding:12px 0}}
.item.urg .tag{{background:{m['urgente']}}}
.it{{font-size:27px;line-height:1.3;color:#1f2937;font-weight:500}}
.rod{{margin-top:auto;padding-bottom:4px;border-top:2px solid {m['destaque']}66;padding-top:26px;display:flex;justify-content:space-between;align-items:flex-end}}
.rod b{{font:800 28px Montserrat,Inter,sans-serif;letter-spacing:2px}}
.rod span{{display:block;font-size:22px;color:{m['suave']};margin-top:6px}}
.fonte{{font-size:19px;color:{m['suave']};text-align:right;max-width:420px;line-height:1.35}}
</style></head><body><div class="bg"></div><div class="wrap">
<div class="top">{logo_html(m)}<div class="data">{esc(c['data'])}</div></div>
<div class="kicker">Boletim da Reforma Tributária</div>
<div class="titulo">{esc(c['chamada'])}</div>
<div class="barra"></div>
<div class="resumo">{esc(c['resumo'])}</div>
<div class="lista">{itens}</div>
<div class="rod"><div><b>{esc(m['nome'])}</b><span>{esc(m['contato'])}</span></div>
<div class="fonte">Fontes oficiais: Receita Federal, CGIBS, DOU, SEFAZ-MS</div></div>
</div></body></html>"""


def main():
    conteudo, marca, saida = sys.argv[1], sys.argv[2], sys.argv[3]
    c = json.loads(Path(conteudo).read_text(encoding="utf-8"))
    pagina = montar(c, MARCAS[marca])
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(pagina, wait_until="networkidle")
        pg.screenshot(path=saida, full_page=False)
        b.close()
    print("ok", saida)


if __name__ == "__main__":
    main()
