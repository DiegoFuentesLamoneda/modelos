"""Construye la web pública de modelos 3D (GitHub Pages) para compartir por WhatsApp.

Uso (desde esta carpeta):  ../decoracion/farol/.venv/Scripts/python construir_web.py
Salida, una carpeta por modelo con todo lo suyo:
  <slug>/index.html   visor 3D (girar, acercar, luz) + foto, con las etiquetas og: para la vista previa de WhatsApp
  <slug>/modelo.m3d   malla simplificada (mismo formato que el visor de modelos-listos, menos triángulos)
  <slug>/foto.jpg     foto grande · <slug>/og.jpg 1200x630 para la vista previa · <slug>/mini.jpg para la portada
y index.html (portada con todos). Los STL/3MF originales nunca se suben: solo la malla reducida.
Para añadir un modelo: una entrada más en PUBLICOS (con el id de modelos-listos/modelos.json) y volver a construir.
"""
import html
import json
import sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "modelos-listos"))
import visor3d  # noqa: E402

BASE = "https://diegofuenteslamoneda.github.io/modelos/"
SITIO = "Modelos 3D"
# Menos triángulos que en la página del taller: se abre desde el móvil y con datos.
visor3d.PRESUPUESTO = [(1_500_000, 280_000), (300_000, 120_000), (0, 60_000)]

PUBLICOS = [  # slug: carpeta y enlace · id: el de modelos-listos/modelos.json · triangulos: tope propio (opcional)
    dict(slug="oso-aura", id="llaveros/oso-aura", nombre="Oso de Aura Museum",
         desc="Llavero de oso en tres colores con el logo de Aura Museum en la camiseta.",
         medidas="38 × 33 × 45 mm", colores="Marrón, blanco y negro"),
    dict(slug="corazon-aura", id="llaveros/corazones-aura", nombre="Corazón de corazones", etiqueta="Prototipo",
         desc="Llavero de corazón formado por corazones, con el logo de Aura Museum.",
         medidas="Unos 45 × 50 mm (tamaño final por definir)", colores="Blanco y rosa", triangulos=110_000),
    dict(slug="cuadro-elche-a", id="decoracion/catalogo/escenas/elche_cuadro_palmeral/A",
         nombre="Cuadro del Palmeral de Elche · cuadrado",
         desc="Cuadro en relieve del Palmeral de Elche. Mueve la luz para ver cómo cambian las sombras del relieve.",
         medidas="30 × 30 cm, relieve de 23 mm", colores="Cuatro colores: cielo, azul, piedra y verde"),
    dict(slug="cuadro-elche-b", id="decoracion/catalogo/escenas/elche_cuadro_palmeral/B",
         nombre="Cuadro del Palmeral de Elche · apaisado",
         desc="Cuadro en relieve del Palmeral con la cúpula de Santa María. Mueve la luz para ver las sombras del relieve.",
         medidas="30 × 20 cm, relieve de 23 mm", colores="Cuatro colores: cielo, azul, piedra y verde"),
]


def imagenes(origen, carpeta, fondo=(243, 244, 241)):
    img = Image.open(origen).convert("RGB")
    grande = img.copy(); grande.thumbnail((1400, 1400)); grande.save(carpeta / "foto.jpg", quality=84, optimize=True)
    mini = img.copy(); mini.thumbnail((640, 640)); mini.save(carpeta / "mini.jpg", quality=82, optimize=True)
    og = Image.new("RGB", (1200, 630), fondo)
    dentro = img.copy(); dentro.thumbnail((1140, 590))
    og.paste(dentro, ((1200 - dentro.width) // 2, (630 - dentro.height) // 2))
    og.save(carpeta / "og.jpg", quality=82, optimize=True)


def main():
    modelos = {m["id"]: m for m in json.loads((RAIZ / "modelos-listos" / "modelos.json").read_text(encoding="utf-8"))}
    plantilla = (AQUI / "plantilla_modelo.html").read_text(encoding="utf-8")
    tarjetas = []
    presupuesto = visor3d.PRESUPUESTO
    for pub in PUBLICOS:
        slug, nombre, desc, etiqueta, tam = pub["slug"], pub["nombre"], pub["desc"], pub.get("etiqueta"), pub["medidas"]
        m = modelos[pub["id"]]
        carpeta = AQUI / slug
        carpeta.mkdir(exist_ok=True)
        archivos = [a for a in m["archivos"] if a.lower().endswith((".stl", ".3mf"))]
        visor3d.PRESUPUESTO = [(0, pub["triangulos"])] if pub.get("triangulos") else presupuesto
        orig, final, _ = visor3d.construir(archivos, carpeta / "modelo.m3d")
        imagenes(RAIZ / m["imagen"], carpeta)
        e = html.escape
        datos = {"nombre": nombre, "m3d": "modelo.m3d", "foto": "foto.jpg"}
        pagina = (plantilla
                  .replace("{{TITULO}}", e(nombre)).replace("{{SITIO}}", e(SITIO))
                  .replace("{{DESC}}", e(desc)).replace("{{URL}}", BASE + slug + "/")
                  .replace("{{OG}}", BASE + slug + "/og.jpg").replace("{{MEDIDAS}}", e(tam))
                  .replace("{{COLORES}}", e(pub["colores"]))
                  .replace("{{ETIQUETA}}", f'<span class="etiqueta">{e(etiqueta)}</span>' if etiqueta else "")
                  .replace("{{DATOS}}", json.dumps(datos, ensure_ascii=False)))
        (carpeta / "index.html").write_text(pagina, encoding="utf-8")
        tarjetas.append(f'<a class="tarjeta" href="{slug}/"><img src="{slug}/mini.jpg" alt="" loading="lazy">'
                        f'<span class="t-nombre">{e(nombre)}</span><span class="t-med">{e(tam)}</span>'
                        f'{f"<span class=etiqueta>{e(etiqueta)}</span>" if etiqueta else ""}</a>')
        print(f"{slug:16} {orig:>9,} -> {final:>7,} triángulos, {(carpeta / 'modelo.m3d').stat().st_size / 1e6:.2f} MB,"
              f" og {(carpeta / 'og.jpg').stat().st_size // 1000} KB, {tam}")
    portada = (AQUI / "plantilla_portada.html").read_text(encoding="utf-8")
    (AQUI / "index.html").write_text(portada.replace("{{SITIO}}", SITIO).replace("{{URL}}", BASE)
                                     .replace("{{OG}}", BASE + PUBLICOS[0]["slug"] + "/og.jpg")
                                     .replace("{{TARJETAS}}", "\n    ".join(tarjetas)), encoding="utf-8")


if __name__ == "__main__":
    main()
