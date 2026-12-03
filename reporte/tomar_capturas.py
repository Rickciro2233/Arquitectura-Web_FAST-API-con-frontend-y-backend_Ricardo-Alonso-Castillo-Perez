"""Toma las capturas de /docs y del frontend contra tus URLs DESPLEGADAS.

Uso:
    pip install playwright && playwright install chromium
    export API_URL=https://tu-api.onrender.com FRONT_URL=https://tuusuario.github.io/tu-repo/
    export USER_EMAIL=tucorreo@gmail.com USER_PASSWORD=tu-contrasena
    python tomar_capturas.py
Las imágenes quedan en ./capturas/
"""
import os
from playwright.sync_api import sync_playwright
API = os.environ["API_URL"].rstrip("/"); FRONT = os.environ["FRONT_URL"]
env = {"USER_EMAIL": os.environ["USER_EMAIL"], "USER_PASSWORD": os.environ["USER_PASSWORD"]}
OUT = "capturas"; os.makedirs(OUT, exist_ok=True)
SWAGGER_LOCAL = os.environ.get("SWAGGER_LOCAL")  # solo para pruebas sin internet
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        # ---------- Swagger /docs ----------
        pg = b.new_page(viewport={"width":1280,"height":900})
        def cdn(route):
            u = route.request.url
            f = u.split("/")[-1].split("?")[0]
            path = ""+os.environ.get("SWAGGER_LOCAL","")+"/" + f
            if os.path.exists(path):
                ct = "text/css" if f.endswith(".css") else "image/png" if f.endswith(".png") else "application/javascript"
                route.fulfill(path=path, content_type=ct)
            else:
                route.abort()
        if SWAGGER_LOCAL: pg.route("**/cdn.jsdelivr.net/**", cdn)
        pg.goto(API + "/docs", timeout=120000); pg.wait_for_selector(".opblock", timeout=120000)
        pg.screenshot(path=f"{OUT}/docs_01_inicio.png")
        # login
        pg.click("#operations-authentication-login_login_post .opblock-summary")
        pg.click("text=Try it out")
        ta = pg.locator("#operations-authentication-login_login_post textarea.body-param__text")
        ta.fill('{"email":"%s","password":"%s"}' % (env["USER_EMAIL"], env["USER_PASSWORD"]))
        pg.click("button.execute"); pg.wait_for_selector(".live-responses-table")
        token = pg.locator("#operations-authentication-login_login_post .live-responses-table .microlight").first.inner_text().strip().strip('"')
        # Enmascara la contraseña en pantalla (cuerpo de la petición y comando curl) antes de la captura
        pg.evaluate("""(pw) => {
            const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (w.nextNode()) { if (w.currentNode.nodeValue.includes(pw)) w.currentNode.nodeValue = w.currentNode.nodeValue.split(pw).join("********"); }
            document.querySelectorAll("textarea").forEach(t => { if (t.value.includes(pw)) t.value = t.value.split(pw).join("********"); });
        }""", env["USER_PASSWORD"])
        pg.locator("#operations-authentication-login_login_post .live-responses-table").scroll_into_view_if_needed()
        pg.mouse.wheel(0, 330)
        pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/docs_02_login.png")
        pg.click("#operations-authentication-login_login_post .opblock-summary")
        # authorize
        pg.click("button.authorize"); pg.fill(".auth-container input[type=text]", token)
        pg.click(".auth-btn-wrapper .authorize"); pg.click("button.btn-done")
        # GET /movies
        pg.click("#operations-Movies-get_movies_movies_get .opblock-summary")
        pg.click("#operations-Movies-get_movies_movies_get >> text=Try it out")
        pg.click("#operations-Movies-get_movies_movies_get button.execute")
        pg.wait_for_selector("#operations-Movies-get_movies_movies_get .live-responses-table")
        pg.locator("#operations-Movies-get_movies_movies_get").scroll_into_view_if_needed()
        pg.screenshot(path=f"{OUT}/docs_03_get_movies.png")
        pg.click("#operations-Movies-get_movies_movies_get .opblock-summary")
        # POST /movies
        sel="#operations-Movies-create_movie_movies_post"
        pg.click(f"{sel} .opblock-summary"); pg.click(f"{sel} >> text=Try it out")
        pg.locator(f"{sel} textarea.body-param__text").fill('{"titulo":"Matrix","descripcion":"Un hacker descubre la verdadera realidad","año":1999,"rating":8.7,"categoria":"Accion"}')
        pg.click(f"{sel} button.execute"); pg.wait_for_selector(f"{sel} .live-responses-table")
        pg.locator(sel).scroll_into_view_if_needed(); pg.screenshot(path=f"{OUT}/docs_04_post_movie.png")
        pg.click(f"{sel} .opblock-summary")
        # sin autorizar -> 403 (mostramos protección)
        pg.close()

        # ---------- Frontend ----------
        pg = b.new_page(viewport={"width":1280,"height":760})
        logs=[]; pg.on("console", lambda m: logs.append(m.text))
        pg.goto(FRONT)
        pg.screenshot(path=f"{OUT}/front_01_login.png")
        pg.fill("#email","incorrecto@correo.com"); pg.fill("#password","mal"); pg.click("#login-btn")
        pg.wait_for_selector("#login-error:not([hidden])"); pg.screenshot(path=f"{OUT}/front_02_login_error.png")
        pg.fill("#email", env["USER_EMAIL"]); pg.fill("#password", env["USER_PASSWORD"]); pg.click("#login-btn")
        pg.wait_for_selector("#movies-body tr"); pg.screenshot(path=f"{OUT}/front_03_lista.png")
        n0 = int(pg.inner_text("#count").strip("()"))
        # CREATE
        pg.fill("#titulo","Interestelar"); pg.fill("#descripcion","Un grupo de astronautas viaja a traves de un agujero de gusano")
        pg.fill("#anio","2014"); pg.fill("#rating","8.6"); pg.fill("#categoria","Ciencia Ficcion")
        pg.screenshot(path=f"{OUT}/front_04_crear_form.png")
        pg.click("#save-btn"); pg.wait_for_selector("text=Interestelar"); pg.screenshot(path=f"{OUT}/front_05_creada.png")
        # UPDATE
        pg.locator("tr", has_text="Interestelar").get_by_text("Editar").click()
        pg.fill("#rating","9.2"); pg.screenshot(path=f"{OUT}/front_06_editar.png")
        pg.click("#save-btn"); pg.wait_for_selector("tr:has-text('Interestelar'):has-text('9.2')"); pg.screenshot(path=f"{OUT}/front_07_actualizada.png")
        # FILTER
        pg.fill("#filter-cat","drama"); pg.click("#filter-form button[type=submit]"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{OUT}/front_08_filtro.png")
        pg.click("#filter-clear"); pg.wait_for_selector(f"#count:has-text('({n0+1})')")
        # validation error
        pg.fill("#titulo","Test"); pg.fill("#descripcion","corta"); pg.fill("#anio","2000"); pg.fill("#rating","5"); pg.fill("#categoria","Accion")
        pg.evaluate("document.getElementById('descripcion').removeAttribute('minlength')")
        pg.click("#save-btn"); pg.wait_for_selector("#form-error:not([hidden])"); pg.screenshot(path=f"{OUT}/front_09_validacion.png")
        pg.click("#cancel-btn") if pg.locator("#cancel-btn").is_visible() else None
        # DELETE
        pg.on("dialog", lambda d: d.accept())
        pg.locator("tr", has_text="Interestelar").get_by_text("Eliminar").click()
        pg.wait_for_selector(f"#count:has-text('({n0})')"); pg.screenshot(path=f"{OUT}/front_10_eliminada.png")
        # logout
        pg.click("#logout-btn"); pg.wait_for_selector("#login-view:not([hidden])")
        print("console errors:", [l for l in logs if "error" in l.lower()])
        print("OK frontend e2e")
        b.close()
finally:
    pass
