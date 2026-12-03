"""Genera el reporte PDF de la Actividad 2 (Tema 4).

Uso:
    pip install reportlab pillow
    python generar_reporte.py --api https://tu-api.onrender.com \
        --repo https://github.com/tuusuario/tu-repo --front https://tuusuario.github.io/tu-repo/
Toma las imágenes de ./capturas/. Si existen github_repo.png o render_deploy.png
(capturas manuales de GitHub y del panel de Render) también las incluye.
Agrega --local para marcar las capturas como pruebas locales (borrador).
"""
import argparse, os
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ap = argparse.ArgumentParser()
ap.add_argument("--api", required=True); ap.add_argument("--repo", required=True)
ap.add_argument("--front", required=True)
ap.add_argument("--autor", default="Ricardo Alonso Castillo Pérez")
ap.add_argument("--capturas", default="capturas"); ap.add_argument("--salida", default="Reporte_Actividad2_Tema4.pdf")
ap.add_argument("--local", action="store_true", help="marcar capturas como pruebas locales")
a = ap.parse_args()

ss = getSampleStyleSheet()
INK = colors.HexColor("#161b2e"); RED = colors.HexColor("#c9303f")
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=17, textColor=INK, spaceBefore=4, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12, textColor=INK, spaceBefore=10, spaceAfter=4)
P = ParagraphStyle("P", parent=ss["BodyText"], fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=6)
CAP = ParagraphStyle("CAP", parent=P, fontSize=9, textColor=colors.HexColor("#555a6b"), alignment=TA_CENTER, spaceAfter=12)
TITLE = ParagraphStyle("T", parent=H1, fontSize=24, leading=28, spaceAfter=4)
CODE = ParagraphStyle("C", fontName="Courier", fontSize=8.5, leading=11, backColor=colors.HexColor("#eef0f5"), borderPadding=6, spaceAfter=10)

def link(u): return f'<link href="{u}" color="#1d4ed8"><u>{u}</u></link>'

def img(name, caption, width=15.5 * cm):
    path = os.path.join(a.capturas, name)
    if not os.path.exists(path): return []
    w, h = PILImage.open(path).size
    pic = Image(path, width=width, height=width * h / w)
    t = Table([[pic]], style=[("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#c4c9d6")), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)])
    suf = " (prueba local)" if a.local else ""
    return [KeepTogether([t, Spacer(1, 3), Paragraph(caption + suf, CAP)])]

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.HexColor("#777"))
    c.drawString(2 * cm, 1.2 * cm, f"Actividad 2 (Tema 4) · {a.autor}")
    c.drawRightString(letter[0] - 2 * cm, 1.2 * cm, f"Página {d.page}"); c.restoreState()

s = []
s += [Paragraph("Despliegue y consumo de API con FastAPI", TITLE),
      Paragraph("Actividad 2 (Tema 4) · Reporte de actividad", P),
      Paragraph(f"<b>Alumno:</b> {a.autor}", P), Spacer(1, 10)]
if a.local:
    s += [Paragraph("<font color='#c9303f'><b>BORRADOR:</b> las capturas de este documento son de pruebas locales. "
                    "Reemplázalas por las capturas en línea y vuelve a generar el PDF.</font>", P)]
rows = [["Enlace a la API desplegada", Paragraph(link(a.api), P)],
        ["Documentación en línea (/docs)", Paragraph(link(a.api.rstrip('/') + '/docs'), P)],
        ["Frontend", Paragraph(link(a.front), P)],
        ["Repositorio de GitHub", Paragraph(link(a.repo), P)]]
t = Table(rows, colWidths=[6.2 * cm, 10.8 * cm])
t.setStyle(TableStyle([("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (0, -1), 10),
                       ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#c4c9d6")),
                       ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef0f5")), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
s += [t, Spacer(1, 14)]
s += [Paragraph("Resumen", H2),
      Paragraph("Se publicó en la nube la API REST de películas desarrollada con FastAPI (autenticación JWT, CRUD sobre SQLite con SQLAlchemy) "
                "y se construyó un frontend en HTML, CSS y JavaScript puro que inicia sesión con JWT y realiza todas las operaciones del CRUD "
                "consumiendo la API desplegada. Se configuró <i>CORSMiddleware</i> para permitir las peticiones desde el navegador.", P)]

s += [Paragraph("1. Repositorio en GitHub", H1),
      Paragraph("El repositorio contiene el backend (<b>backend/</b>) y el frontend (<b>frontend/</b>). Se generó <b>requirements.txt</b> con versiones fijas "
                "(incluye SQLAlchemy, necesaria para la base de datos) y un <b>.gitignore</b> que excluye <b>venv/</b> y el archivo <b>.env</b> con los secretos.", P),
      Paragraph("requirements.txt", H2),
      Preformatted("fastapi==0.165.1\nuvicorn[standard]==0.55.0\nPyJWT==2.15.1\npython-dotenv==1.2.4\nSQLAlchemy==2.1.9", CODE),
      Paragraph(".gitignore (fragmento)", H2),
      Preformatted("venv/\n.venv/\nenv/\n.env\n__pycache__/\n*.py[cod]", CODE)]
s += img("github_repo.png", "Figura 1. Repositorio en GitHub con el código del backend y del frontend.")

s += [Paragraph("2. Despliegue de la API", H1),
      Paragraph(f"La API se despliega en Render conectando el repositorio de GitHub. Comando de inicio: "
                f"<font face='Courier'>uvicorn main:app --host 0.0.0.0 --port $PORT</font>. Las credenciales y la clave JWT se configuran como "
                f"variables de entorno en Render (no están en el repositorio). La documentación interactiva es accesible en: {link(a.api.rstrip('/') + '/docs')}", P)]
s += img("render_deploy.png", "Figura 2. Servicio desplegado en Render.")
s += [Paragraph("Pruebas en /docs en línea", H2)]
s += img("docs_01_inicio.png", "Figura 3. Documentación Swagger (/docs) accesible en línea.")
s += img("docs_02_login.png", "Figura 4. POST /login: respuesta 200 con el token JWT.")
s += img("docs_03_get_movies.png", "Figura 5. GET /movies con el token (botón Authorize): respuesta 200.")
s += img("docs_04_post_movie.png", "Figura 6. POST /movies: película creada (201).")

s += [PageBreak(), Paragraph("3. Frontend consumidor", H1),
      Paragraph("Interfaz web sencilla (HTML/CSS/JavaScript, sin dependencias) alojada por separado de la API. Usa <font face='Courier'>fetch</font> para: "
                "iniciar sesión (<b>POST /login</b>), guardar el JWT en <i>sessionStorage</i> y enviarlo en el encabezado "
                "<font face='Courier'>Authorization: Bearer</font> en cada petición; listar (<b>GET /movies</b>), filtrar por categoría (<b>GET /movies/?category=</b>), "
                "crear (<b>POST</b>), editar (<b>PUT</b>) y eliminar (<b>DELETE</b>) películas. Si el token expira (401) regresa al login. "
                "Para que el navegador permita estas peticiones entre dominios, la API usa <b>CORSMiddleware</b>:", P),
      Preformatted("app.add_middleware(\n    CORSMiddleware,\n    allow_origins=ORIGINS,   # variable CORS_ORIGINS (por defecto '*')\n"
                   "    allow_credentials=False,\n    allow_methods=['*'],\n    allow_headers=['*'],\n)", CODE)]
for n, c in [("front_01_login.png", "Figura 7. Pantalla de inicio de sesión."),
             ("front_02_login_error.png", "Figura 8. Credenciales incorrectas: error 401 mostrado al usuario."),
             ("front_03_lista.png", "Figura 9. READ: listado de películas obtenido de la API (con JWT)."),
             ("front_04_crear_form.png", "Figura 10. CREATE: formulario con datos de una nueva película."),
             ("front_05_creada.png", "Figura 11. CREATE: la película aparece en la lista tras el POST."),
             ("front_06_editar.png", "Figura 12. UPDATE: edición de una película existente."),
             ("front_07_actualizada.png", "Figura 13. UPDATE: el rating se actualizó (PUT)."),
             ("front_08_filtro.png", "Figura 14. Filtro por categoría."),
             ("front_09_validacion.png", "Figura 15. Validación de la API (422) mostrada en el formulario."),
             ("front_10_eliminada.png", "Figura 16. DELETE: la película fue eliminada.")]:
    s += img(n, c, 15 * cm)

s += [Paragraph("Conclusiones", H1),
      Paragraph("La API quedó publicada y accesible en línea, protegida con JWT, y el frontend demuestra el flujo completo: autenticación, consumo de endpoints protegidos "
                "y operaciones CRUD. El principal aprendizaje fue la separación entre dominios (frontend y API), que obliga a configurar CORS, "
                "y el manejo seguro de secretos mediante variables de entorno en lugar de subirlos al repositorio.", P)]
SimpleDocTemplate(a.salida, pagesize=letter, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                  title="Actividad 2 (Tema 4) - Despliegue y consumo de API con FastAPI", author=a.autor).build(s, onFirstPage=footer, onLaterPages=footer)
print("PDF generado:", a.salida)
