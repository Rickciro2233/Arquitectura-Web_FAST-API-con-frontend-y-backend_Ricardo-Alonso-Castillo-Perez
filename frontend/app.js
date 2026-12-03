"use strict";

const API = (window.API_URL || "").replace(/\/+$/, "");
const TOKEN_KEY = "jwt_token";

const $ = (id) => document.getElementById(id);
const els = {
  loginView: $("login-view"), appView: $("app-view"),
  loginForm: $("login-form"), loginError: $("login-error"), loginBtn: $("login-btn"),
  body: $("movies-body"), count: $("count"), empty: $("empty"),
  form: $("movie-form"), formTitle: $("form-title"), formError: $("form-error"),
  cancel: $("cancel-btn"), toast: $("toast"),
};
$("api-url").textContent = API;

// ---------- Utilidades ----------
const getToken = () => sessionStorage.getItem(TOKEN_KEY);
const setToken = (t) => sessionStorage.setItem(TOKEN_KEY, t);
const clearToken = () => sessionStorage.removeItem(TOKEN_KEY);

let toastTimer;
function toast(msg, isError = false) {
  els.toast.textContent = msg;
  els.toast.className = "toast" + (isError ? " bad" : "");
  els.toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (els.toast.hidden = true), 3500);
}

function show(el, msg) { el.textContent = msg; el.hidden = !msg; }

// Convierte el error de FastAPI (string o lista de errores de validación) en texto legible
function errorText(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail.map((e) => (e.loc ? e.loc.slice(1).join(".") + ": " : "") + e.msg).join(" | ");
  }
  return data.message || fallback;
}

// Envoltorio de fetch que agrega el JWT y maneja sesión expirada
async function api(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;
  let res;
  try {
    res = await fetch(API + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  } catch (e) {
    throw new Error("No se pudo conectar con la API. Si está en Render (plan gratuito) puede tardar ~1 minuto en despertar; reintenta.");
  }
  let data = null;
  try { data = await res.json(); } catch (_) {}
  if (res.status === 401 && path !== "/login") {
    logout("Tu sesión expiró. Vuelve a iniciar sesión.");
    throw new Error("Sesión expirada");
  }
  if (!res.ok) throw new Error(errorText(data, "Error " + res.status));
  return data;
}

// ---------- Vistas ----------
function showApp() {
  els.loginView.hidden = true;
  els.appView.hidden = false;
  loadMovies();
}
function logout(msg) {
  clearToken();
  els.appView.hidden = true;
  els.loginView.hidden = false;
  resetForm();
  if (msg) show(els.loginError, msg);
}

// ---------- Login ----------
els.loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  show(els.loginError, "");
  const email = $("email").value.trim();
  const password = $("password").value;
  if (!email || !password) return show(els.loginError, "Escribe tu correo y contraseña.");
  els.loginBtn.disabled = true;
  els.loginBtn.textContent = "Entrando…";
  try {
    const token = await api("/login", { method: "POST", body: { email, password } });
    setToken(token); // la API devuelve el JWT como string JSON
    $("password").value = "";
    showApp();
  } catch (err) {
    show(els.loginError, err.message);
  } finally {
    els.loginBtn.disabled = false;
    els.loginBtn.textContent = "Entrar";
  }
});
$("logout-btn").addEventListener("click", () => logout());

// ---------- READ ----------
let currentFilter = "";
async function loadMovies() {
  try {
    const path = currentFilter ? "/movies/?category=" + encodeURIComponent(currentFilter) : "/movies";
    render(await api(path));
  } catch (err) {
    if (err.message !== "Sesión expirada") toast(err.message, true);
  }
}

function render(movies) {
  els.body.innerHTML = "";
  els.count.textContent = "(" + movies.length + ")";
  els.empty.hidden = movies.length > 0;
  for (const m of movies) {
    const tr = document.createElement("tr");
    const cells = [m.id, m.titulo, m["año"], m.categoria, Number(m.rating).toFixed(1)];
    cells.forEach((v, i) => {
      const td = document.createElement("td");
      td.textContent = v;           // textContent evita inyección de HTML
      if (i === 1) td.title = m.descripcion;
      tr.appendChild(td);
    });
    const act = document.createElement("td");
    act.className = "actions-col";
    const edit = Object.assign(document.createElement("button"), { className: "btn small", type: "button", textContent: "Editar" });
    edit.addEventListener("click", () => startEdit(m));
    const del = Object.assign(document.createElement("button"), { className: "btn small danger", type: "button", textContent: "Eliminar" });
    del.addEventListener("click", () => removeMovie(m));
    act.append(edit, del);
    tr.appendChild(act);
    els.body.appendChild(tr);
  }
}

$("filter-form").addEventListener("submit", (e) => {
  e.preventDefault();
  currentFilter = $("filter-cat").value.trim();
  loadMovies();
});
$("filter-clear").addEventListener("click", () => {
  $("filter-cat").value = "";
  currentFilter = "";
  loadMovies();
});

// ---------- CREATE / UPDATE ----------
function resetForm() {
  els.form.reset();
  $("movie-id").value = "";
  els.formTitle.textContent = "Nueva película";
  $("save-btn").textContent = "Guardar película";
  els.cancel.hidden = true;
  show(els.formError, "");
}

function startEdit(m) {
  $("movie-id").value = m.id;
  $("titulo").value = m.titulo;
  $("descripcion").value = m.descripcion;
  $("anio").value = m["año"];
  $("rating").value = m.rating;
  $("categoria").value = m.categoria;
  els.formTitle.textContent = "Editar película #" + m.id;
  $("save-btn").textContent = "Actualizar película";
  els.cancel.hidden = false;
  show(els.formError, "");
  $("titulo").focus();
}
els.cancel.addEventListener("click", resetForm);

els.form.addEventListener("submit", async (e) => {
  e.preventDefault();
  show(els.formError, "");
  const payload = {
    titulo: $("titulo").value.trim(),
    descripcion: $("descripcion").value.trim(),
    "año": parseInt($("anio").value, 10),
    rating: parseFloat($("rating").value),
    categoria: $("categoria").value.trim(),
  };
  const id = $("movie-id").value;
  $("save-btn").disabled = true;
  try {
    const res = await api(id ? "/movies/" + id : "/movies", { method: id ? "PUT" : "POST", body: payload });
    toast(res.message || "Guardado");
    resetForm();
    loadMovies();
  } catch (err) {
    if (err.message !== "Sesión expirada") show(els.formError, err.message);
  } finally {
    $("save-btn").disabled = false;
  }
});

// ---------- DELETE ----------
async function removeMovie(m) {
  if (!confirm("¿Eliminar \"" + m.titulo + "\"?")) return;
  try {
    const res = await api("/movies/" + m.id, { method: "DELETE" });
    toast(res.message || "Eliminada");
    if ($("movie-id").value === String(m.id)) resetForm();
    loadMovies();
  } catch (err) {
    if (err.message !== "Sesión expirada") toast(err.message, true);
  }
}

// ---------- Arranque ----------
if (getToken()) showApp();
