"use strict";
import { languages, preferredLanguage, rememberLanguage } from "./language.js";

const app = document.querySelector("#app");
const words = {
  ru: {
    usersSub: "Управление доступом к CRM.",
    addUser: "Добавить пользователя",
    role: "Роль",
    member: "Сотрудник",
    admin: "Администратор",
    remove: "Удалить",
    confirmRemove: "Удалить доступ для",
    noUsers: "Пользователей пока нет",
    selfUser: "Ваш аккаунт",
    lastAdmin: "Последний администратор",
    overview: "Обзор",
    leads: "Заявки",
    logout: "Выйти",
    login: "Войти",
    email: "Электронная почта",
    password: "Пароль",
    welcome: "Сервисный офис",
    welcomeText: "Обрабатывайте заявки и отслеживайте их статус.",
    loginHint: "Войдите, чтобы продолжить работу.",
    overviewSub: "Всё важное для работы сегодня.",
    leadsSub: "Заявки и ход работы по ним.",
    recent: "Последние заявки",
    all: "Все заявки",
    noLeads: "Заявок пока нет",
    noLeadsText: "Импортированные заявки появятся здесь.",
    new: "Новая",
    in_progress: "В работе",
    done: "Выполнена",
    closed: "Закрыта",
    status: "Статус",
    note: "Заметка",
    save: "Сохранить",
    saved: "Сохранено",
    back: "Назад",
    contact: "Контакт",
    service: "Услуга",
    area: "Район",
    message: "Сообщение",
    received: "Получена",
    language: "Язык",
    noMessage: "Сообщение не указано",
    refresh: "Обновить",
    users: "Пользователи",
    unavailable: "Сервис временно недоступен. Попробуйте ещё раз чуть позже.",
    unavailableText: "Не удалось загрузить данные. Попробуйте обновить страницу.",
    loading: "Загрузка…",
    search: "Поиск",
    filter: "Все статусы",
    total: "Всего заявок",
    newLeads: "Новые заявки",
    retry: "Повторить",
    noResults: "Ничего не найдено",
    noResultsText: "Измените поиск или фильтр.",
    conflict: "Карточку изменили в другой вкладке. Сверьте сохранённые данные ниже со своим черновиком, прежде чем сохранить его.",
    invalid_credentials: "Проверьте адрес почты и пароль.",
    rate_limited: "Слишком много попыток входа. Попробуйте через десять минут.",
    unauthorized: "Чтобы продолжить, войдите снова.",
    invalid_request: "Проверьте введённые данные.",
    statusAndNote: "Статус и заметка",
    navigation: "Навигация",
    forbidden: "Откройте рабочее пространство и попробуйте снова.",
    csrf: "Обновите страницу и попробуйте снова.",
    too_large: "Запрос слишком большой.",
    invalid_type: "Не удалось обработать формат запроса.",
    not_found: "Не удалось найти запись.",
    admin_required: "Требуются права администратора.",
    access_denied: "У этого аккаунта нет доступа к рабочему пространству.",
    user_exists: "У этого пользователя уже есть доступ.",
    self_remove: "Нельзя удалить собственный доступ.",
    last_admin: "В рабочем пространстве должен остаться администратор.",
    server_error: "Не удалось выполнить запрос.",
    general: "Общий запрос",
    inspection: "Осмотр",
    repair: "Ремонт",
    installation: "Установка",
    maintenance: "Обслуживание",
    other: "Другое",
  },
  et: {
    usersSub: "Halda ligipääsu CRM-ile.",
    addUser: "Lisa kasutaja",
    role: "Roll",
    member: "Töötaja",
    admin: "Administraator",
    remove: "Eemalda",
    confirmRemove: "Eemalda ligipääs kasutajalt",
    noUsers: "Kasutajaid veel pole",
    selfUser: "Sinu konto",
    lastAdmin: "Viimane administraator",
    overview: "Ülevaade",
    leads: "Päringud",
    logout: "Logi välja",
    login: "Logi sisse",
    email: "E-post",
    password: "Parool",
    welcome: "Teenindusbüroo",
    welcomeText: "Halda päringuid ja jälgi nende olekut.",
    loginHint: "Töö jätkamiseks logi sisse.",
    overviewSub: "Kõik oluline tänaseks tööks.",
    leadsSub: "Päringud ja nende tööjärg.",
    recent: "Viimased päringud",
    all: "Kõik päringud",
    noLeads: "Päringuid veel pole",
    noLeadsText: "Imporditud päringud ilmuvad siia.",
    new: "Uus",
    in_progress: "Töös",
    done: "Tehtud",
    closed: "Suletud",
    status: "Staatus",
    note: "Märkus",
    save: "Salvesta",
    saved: "Salvestatud",
    back: "Tagasi",
    contact: "Kontakt",
    service: "Teenus",
    area: "Piirkond",
    message: "Sõnum",
    received: "Saabunud",
    language: "Keel",
    noMessage: "Sõnumit pole lisatud",
    refresh: "Värskenda",
    users: "Kasutajad",
    unavailable: "Teenus pole ajutiselt saadaval. Proovi veidi hiljem uuesti.",
    unavailableText: "Andmeid ei saanud laadida. Proovi lehte värskendada.",
    loading: "Laadimine…",
    search: "Otsi",
    filter: "Kõik staatused",
    total: "Päringuid kokku",
    newLeads: "Uued päringud",
    retry: "Proovi uuesti",
    noResults: "Tulemusi ei leitud",
    noResultsText: "Muuda otsingut või filtrit.",
    conflict: "Keegi muutis seda päringut teises aknas. Võrdle allolevaid salvestatud andmeid oma mustandiga, enne kui uuesti salvestad.",
    invalid_credentials: "Kontrolli e-posti aadressi ja parooli.",
    rate_limited: "Liiga palju sisselogimiskatseid. Proovi kümne minuti pärast uuesti.",
    unauthorized: "Jätkamiseks logi uuesti sisse.",
    invalid_request: "Kontrolli sisestatud andmeid.",
    statusAndNote: "Staatus ja märkus",
    navigation: "Navigeerimine",
    forbidden: "Ava töölaud ja proovi uuesti.",
    csrf: "Värskenda lehte ja proovi uuesti.",
    too_large: "Päring on liiga mahukas.",
    invalid_type: "Päringu vormingut ei saanud töödelda.",
    not_found: "Kirjet ei leitud.",
    admin_required: "Vajalikud on administraatori õigused.",
    access_denied: "Sellel kontol puudub töölauale ligipääs.",
    user_exists: "Sellel kasutajal on juba ligipääs.",
    self_remove: "Enda ligipääsu ei saa eemaldada.",
    last_admin: "Töölauale peab jääma vähemalt üks administraator.",
    server_error: "Päringut ei õnnestunud täita.",
    general: "Üldine päring",
    inspection: "Ülevaatus",
    repair: "Remont",
    installation: "Paigaldus",
    maintenance: "Hooldus",
    other: "Muu",
  },
  en: {
    usersSub: "Manage access to Service Office.",
    addUser: "Add user",
    role: "Role",
    member: "Staff member",
    admin: "Administrator",
    remove: "Remove",
    confirmRemove: "Remove access for",
    noUsers: "No users yet",
    selfUser: "Your account",
    lastAdmin: "Last administrator",
    overview: "Overview",
    leads: "Enquiries",
    logout: "Sign out",
    login: "Sign in",
    email: "Email address",
    password: "Password",
    welcome: "Service Office",
    welcomeText: "Manage enquiries and track their status.",
    loginHint: "Sign in to access your workspace.",
    overviewSub: "Your latest enquiries.",
    leadsSub: "Track enquiries and the work in progress.",
    recent: "Recent enquiries",
    all: "All enquiries",
    noLeads: "No enquiries yet",
    noLeadsText: "Imported enquiries will appear here.",
    new: "New",
    in_progress: "In progress",
    done: "Completed",
    closed: "Closed",
    status: "Status",
    note: "Note",
    save: "Save",
    saved: "Saved",
    back: "Back",
    contact: "Contact",
    service: "Service",
    area: "Area",
    message: "Message",
    received: "Received",
    language: "Language",
    noMessage: "No message provided",
    refresh: "Refresh",
    users: "Users",
    unavailable: "Service temporarily unavailable. Try again shortly.",
    unavailableText: "Couldn’t load the data. Try refreshing the page.",
    loading: "Loading…",
    search: "Search",
    filter: "All statuses",
    total: "Total enquiries",
    newLeads: "New enquiries",
    retry: "Try again",
    noResults: "No results found",
    noResultsText: "Try another search or change the filter.",
    conflict: "Someone updated this enquiry in another session. Compare the saved version below with your draft before saving again.",
    invalid_credentials: "Check your email address and password.",
    rate_limited: "Too many sign-in attempts. Try again in ten minutes.",
    unauthorized: "Sign in again to continue.",
    invalid_request: "Check the information you entered.",
    statusAndNote: "Status and note",
    navigation: "Navigation",
    forbidden: "Open Service Office and try again.",
    csrf: "Refresh the page and try again.",
    too_large: "The request is too large.",
    invalid_type: "The request format couldn’t be processed.",
    not_found: "This item couldn’t be found.",
    admin_required: "You need administrator access to do this.",
    access_denied: "This account does not have access to Service Office.",
    user_exists: "This user already has access.",
    self_remove: "You can’t remove your own access.",
    last_admin: "Service Office must have at least one administrator.",
    server_error: "The request couldn’t be completed.",
    general: "General enquiry",
    inspection: "Inspection",
    repair: "Repair",
    installation: "Installation",
    maintenance: "Maintenance",
    other: "Other",
  },
};
let lang = preferredLanguage();
let state = {
  user: null,
  role: null,
  managedUsers: null,
  usersError: null,
  loginError: null,
  csrf: null,
  page: "overview",
  leads: null,
  lead: null,
  search: "",
  filter: "",
  error: null,
};
const t = (k) => Object.hasOwn(words[lang], k) ? words[lang][k] : k;
const e = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const locale = () => languages[lang].locale;
const fmt = (n) => Number(n || 0).toLocaleString(locale());
const date = (v) => {
  if (!v) return "—";
  const d = new Date(v);
  return isNaN(d)
    ? e(v)
    : d.toLocaleDateString(locale(), {
        day: "numeric",
        month: "short",
        year: "numeric",
        ...(/^\d{4}-\d{2}-\d{2}$/.test(v) ? { timeZone: "UTC" } : {}),
      });
};
const languageName = (language) => Object.hasOwn(languages, language)
  ? new Intl.DisplayNames([locale()], { type: "language" }).of(language)
  : "—";
const errorKey = (error) => Object.hasOwn(words[lang], error.code) ? error.code : "unavailableText";
const icon = { overview: "▦", leads: "▤", users: "♙" };
async function api(path, opts = {}) {
  let headers = { ...(opts.headers || {}) };
  if (opts.body && !headers["Content-Type"])
    headers["Content-Type"] = "application/json";
  if (opts.method && opts.method !== "GET")
    headers["X-CSRF-Token"] = state.csrf || "";
  let r = await fetch(path, { credentials: "same-origin", ...opts, headers });
  let data = await r.json().catch(() => ({}));
  if (!r.ok) {
    const code = data.code || "";
    throw Object.assign(new Error(t(errorKey({ code }))), { code, status: r.status });
  }
  return data;
}
function language() {
  return `<div class="lang" role="group" aria-label="${t("language")}">${Object.entries(languages).map(([code, language]) => `<button type="button" data-lang="${code}" lang="${code}" aria-label="${language.name}" aria-pressed="${lang === code}" class="${lang === code ? "active" : ""}">${code.toUpperCase()}</button>`).join("")}</div>`;
}
function brand() {
  return `<a class="brand" href="/" aria-label="Service Office"><strong>Service Office</strong></a>`;
}
function empty(title, body) {
  return `<div class="empty"><strong>${e(title)}</strong><span>${e(body || "")}</span></div>`;
}
function status(s) {
  return `<span class="badge ${e(s)}">${e(t(s || "new"))}</span>`;
}
function nav() {
  return ["overview", "leads", ...(state.role === "admin" ? ["users"] : [])]
    .map(
      (k) =>
        `<button data-page="${k}" class="${state.page === k ? "active" : ""}" ${state.page === k ? 'aria-current="page"' : ""}><i aria-hidden="true">${icon[k]}</i><span>${t(k)}</span></button>`,
    )
    .join("");
}
function shell(content) {
  return `<div class="shell"><aside class="sidebar">${brand()}<nav class="nav" aria-label="${t("navigation")}">${nav()}</nav><div class="side-bottom"><div class="user">${e(state.user)}</div><button data-action="logout">↪ <span>${t("logout")}</span></button></div></aside><main class="main"><header class="topbar"><div class="topbar-label">Service Office / ${t(state.page)}</div>${language()}</header><div class="content">${content}</div></main><nav class="mobile-nav" aria-label="${t("navigation")}">${nav()}<button data-action="logout"><i aria-hidden="true">↪</i>${t("logout")}</button></nav></div>`;
}
function login() {
  const error = state.loginError ? t(state.loginError) : "";
  app.innerHTML = `<div class="login"><div class="login-aside">${brand()}<div><h1>${t("welcome")}</h1><p>${t("welcomeText")}</p></div><div class="notice">Service Office</div></div><div class="login-form"><div class="login-box"><div class="login-top"><div class="login-mobile-brand">${brand()}</div>${language()}</div><h1>${t("login")}</h1><p class="sub">${t("loginHint")}</p><form id="login-form">${error ? `<div class="error" role="alert">${e(error)}</div>` : ""}<label class="field">${t("email")}<input name="email" type="email" autocomplete="username" required></label><label class="field">${t("password")}<input name="password" type="password" autocomplete="current-password" required></label><button class="button primary" type="submit">${t("login")}</button></form></div></div></div>`;
}
function head(title, sub, actions = "") {
  return `<div class="pagehead"><div><h1>${t(title)}</h1><p class="sub">${t(sub)}</p></div>${actions}</div>`;
}
function metric(label, value, note = "") {
  return `<div class="metric"><div class="metric-label">${t(label)}</div><div class="metric-value">${value === null || value === undefined ? "—" : fmt(value)}</div>${note ? `<div class="metric-note">${e(note)}</div>` : ""}</div>`;
}
function leadRows(rows) {
  return rows
    .map(
      (x) =>
        `<button class="list-row click" data-lead="${e(x.id)}"><div><div class="row-title">${e(x.name || x.ref || "—")}</div><div class="row-meta">${e(x.service ? t(x.service) : "—")} · ${date(x.created_at)}</div></div>${status(x.status)}</button>`,
    )
    .join("");
}
function overview() {
  return (
    head(
      "overview",
      "overviewSub",
      `<button class="button" data-action="refresh">↻ ${t("refresh")}</button>`,
    ) +
    `<div class="grid metrics">${metric("newLeads", state.leads?.filter((x) => x.status === "new").length)}${metric("total", state.leads?.length)}${metric("in_progress", state.leads?.filter((x) => x.status === "in_progress").length)}${metric("done", state.leads?.filter((x) => x.status === "done").length)}</div><section class="panel"><div class="panel-head"><h2>${t("recent")}</h2><button class="textlink" data-page="leads">${t("all")}</button></div>${state.leads === null ? empty(t("loading")) : state.leads.length ? leadRows(state.leads.slice(0, 5)) : empty(t("noLeads"), t("noLeadsText"))}</section>`
  );
}
function leads() {
  let rows = (state.leads || []).filter(
    (x) =>
      (!state.filter || x.status === state.filter) &&
      (!state.search ||
        [x.name, x.phone, x.email, t(x.service), x.ref].some((v) =>
          String(v || "")
            .toLowerCase()
            .includes(state.search.toLowerCase()),
        )),
  );
  return (
    head("leads", "leadsSub") +
    `<div class="toolbar lead-toolbar"><label class="field"><span class="sr-only">${t("search")}</span><input id="search" type="search" placeholder="${t("search")}" value="${e(state.search)}"></label><label class="field"><span class="sr-only">${t("status")}</span><select id="filter"><option value="">${t("filter")}</option>${["new", "in_progress", "done", "closed"].map((s) => `<option value="${s}" ${state.filter === s ? "selected" : ""}>${t(s)}</option>`).join("")}</select></label></div><section class="panel">${state.leads === null ? empty(t("loading")) : rows.length ? leadRows(rows) : state.leads.length ? empty(t("noResults"), t("noResultsText")) : empty(t("noLeads"), t("noLeadsText"))}</section>`
  );
}
function leadDetail() {
  let x = state.lead;
  if (!x) return empty(t("loading"));
  return `<button class="textlink back" data-action="back-leads">← ${t("back")}</button><div class="pagehead"><div><h1>${e(x.name || x.ref || t("leads"))}</h1><p class="sub">${e(x.ref || "")} ${date(x.created_at)}</p></div>${status(x.status)}</div><div class="grid detail-layout"><section class="panel"><div class="panel-head"><h2>${t("message")}</h2></div><div class="panel-body"><dl class="details"><div><dt>${t("contact")}</dt><dd>${e(x.phone || "—")}<br>${e(x.email || "")}</dd></div><div><dt>${t("service")}</dt><dd>${e(x.service ? t(x.service) : "—")}</dd></div><div><dt>${t("area")}</dt><dd>${e(x.area || "—")}</dd></div><div><dt>${t("language")}</dt><dd>${e(languageName(x.language))}</dd></div><div class="wide"><dt>${t("message")}</dt><dd class="message-body">${e(x.message || t("noMessage"))}</dd></div></dl></div></section><section class="panel"><div class="panel-head"><h2>${t("statusAndNote")}</h2></div><form id="lead-form" class="panel-body stack"><label class="field">${t("status")}<select name="status">${["new", "in_progress", "done", "closed"].map((s) => `<option value="${s}" ${x.status === s ? "selected" : ""}>${t(s)}</option>`).join("")}</select></label><label class="field"><span id="lead-note-label">${t("note")}</span><textarea name="note" aria-labelledby="lead-note-label">${e(x.note || "")}</textarea></label><button class="button primary">${t("save")}</button><div id="save-result" aria-live="polite"></div></form></section></div>`;
}
function usersPage() {
  const rows = state.managedUsers === null ? `<div class="panel-body">${e(t("loading"))}</div>` : state.managedUsers.length ? state.managedUsers.map((user) => {
    const self = user.email.toLowerCase() === String(state.user).toLowerCase();
    const last = user.role === "admin" && state.managedUsers.filter((u) => u.role === "admin").length <= 1;
    return `<div class="list-row user-row"><div><div class="row-title">${e(user.email)}</div><div class="row-meta">${e(t(user.role))}</div></div>${self || last ? `<span class="notice">${e(t(self ? "selfUser" : "lastAdmin"))}</span>` : `<button class="button" data-remove-user="${e(user.email)}">${t("remove")}</button>`}</div>`;
  }).join("") : empty(t("noUsers"));
  return head("users", "usersSub") + `<div class="grid users-layout"><section class="panel"><div class="panel-head"><h2>${t("users")}</h2></div><div id="users-list">${state.usersError ? `<div class="error" role="alert">${e(t(state.usersError))} <button class="textlink" data-action="users-retry">${t("retry")}</button></div>` : rows}</div></section><section class="panel"><div class="panel-head"><h2>${t("addUser")}</h2></div><form id="user-form" class="panel-body stack"><label class="field">${t("email")}<input type="email" name="email" required autocomplete="off"></label><label class="field">${t("role")}<select name="role"><option value="member">${t("member")}</option><option value="admin">${t("admin")}</option></select></label><div id="user-result" aria-live="polite"></div><button class="button primary" type="submit">${t("addUser")}</button></form></section></div>`;
}
async function loadUsers() {
  try {
    const data = await api("/api/users");
    state.managedUsers = data.users;
    state.usersError = null;
  } catch (err) { state.usersError = errorKey(err); }
  if (state.page === "users") {
    const list = document.querySelector("#users-list");
    if (list) { const holder = document.createElement("div"); holder.innerHTML = usersPage(); list.innerHTML = holder.querySelector("#users-list").innerHTML; }
  }
}
function render() {
  document.documentElement.lang = lang;
  if (!state.user) {
    login();
    return;
  }
  let content = overview();
  if (state.page === "leads") content = state.lead ? leadDetail() : leads();
  if (state.page === "users" && state.role === "admin") content = usersPage();
  app.innerHTML = shell(
    (state.error
      ? `<div class="error global-error" role="alert">${e(t(state.error))} <button class="textlink" data-action="refresh">${t("retry")}</button></div>`
      : "") + content,
  );
}
async function loadBasics() {
  try {
    const {leads} = await api("/api/leads");
    state.leads = leads;
    state.error = null;
  } catch (err) {
    state.leads = null;
    state.error = errorKey(err);
  }
  render();
}
app.addEventListener("click", async (ev) => {
  let el = ev.target.closest("button");
  if (!el) return;
  try {
    if (el.dataset.lang) {
      if (el.dataset.lang === lang) return;
      const form = app.querySelector("form");
      const fields = form ? new FormData(form) : null;
      lang = el.dataset.lang;
      rememberLanguage(lang);
      render();
      const translatedForm = form && document.getElementById(form.id);
      if (translatedForm) {
        for (const [name, value] of fields) translatedForm.elements.namedItem(name).value = value;
      }
      app.querySelector(`[data-lang="${lang}"]`).focus();
      return;
    }
    if (el.dataset.page) {
      state.page = el.dataset.page;
      state.lead = null;
      state.error = null;
      render();
      if (state.page === "users" && state.role === "admin") await loadUsers();
      return;
    }
    if (el.dataset.removeUser && state.role === "admin") {
      const user = state.managedUsers?.find((u) => u.email === el.dataset.removeUser);
      const isSelf = user?.email.toLowerCase() === String(state.user).toLowerCase();
      const last = user?.role === "admin" && state.managedUsers.filter((u) => u.role === "admin").length <= 1;
      if (!user || isSelf || last || !confirm(`${t("confirmRemove")} ${user.email}?`)) return;
      try { await api("/api/users/" + encodeURIComponent(user.email), {method: "DELETE"}); await loadUsers(); }
      catch (err) { const list = document.querySelector("#users-list"); const alert = document.createElement("div"); alert.className = "error"; alert.setAttribute("role", "alert"); alert.textContent = t(errorKey(err)); list.prepend(alert); }
      return;
    }
    if (el.dataset.action === "users-retry") { await loadUsers(); return; }
    if (el.dataset.lead) {
      let d = await api("/api/leads/" + encodeURIComponent(el.dataset.lead));
      state.lead = d.lead;
      state.page = "leads";
      render();
      return;
    }
    if (el.dataset.action === "back-leads") {
      state.lead = null;
      render();
    }
    if (el.dataset.action === "logout") {
      await api("/api/logout", { method: "POST", body: "{}" });
      location.replace("/");
      return;
    }
    if (el.dataset.action === "refresh") await loadBasics();
  } catch (err) {
    state.error = errorKey(err);
    render();
  }
});
app.addEventListener("change", (ev) => {
  if (ev.target.id === "filter") {
    state.filter = ev.target.value;
    render();
  }
});
app.addEventListener("input", (ev) => {
  if (ev.target.id === "search") {
    let pos = ev.target.selectionStart;
    state.search = ev.target.value;
    render();
    let input = document.querySelector("#search");
    input.focus();
    input.setSelectionRange(pos, pos);
  }
});
app.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  let form = ev.target,
    button = form.querySelector('button[type="submit"],button:not([type])');
  if (button) button.disabled = true;
  try {
    if (form.id === "login-form") {
      let f = new FormData(form),
        d = await api("/api/login", {
          method: "POST",
          body: JSON.stringify({
            email: f.get("email"),
            password: f.get("password"),
          }),
        });
      state.user = d.user;
      state.csrf = d.csrf;
      state.role = d.role;
      state.loginError = null;
      render();
      await loadBasics();
    }
    if (form.id === "user-form" && state.role === "admin") {
      const f = new FormData(form);
      await api("/api/users", {method: "POST", body: JSON.stringify({email: f.get("email"), role: f.get("role")})});
      form.reset();
      await loadUsers();
      document.querySelector("#user-result").textContent = t("saved");
    }
    if (form.id === "lead-form") {
      let f = new FormData(form),
        d = await api("/api/leads/" + encodeURIComponent(state.lead.id), {
          method: "PATCH",
          body: JSON.stringify({
            revision: state.lead.revision,
            status: f.get("status"),
            note: f.get("note"),
          }),
        });
      state.lead = d.lead;
      state.leads = (state.leads || []).map((x) =>
        x.id === d.lead.id ? d.lead : x,
      );
      render();
      document.querySelector("#save-result").textContent = t("saved");
    }
  } catch (err) {
    if (form.id === "login-form") { state.loginError = errorKey(err); render(); }
    else if (form.id === "user-form") { const result = document.querySelector("#user-result"); result.className = "error"; result.textContent = t(errorKey(err)); }
    else {
      let result = document.querySelector("#save-result");
      if (result) {
        result.className = "error";
        result.textContent = t(errorKey(err));
        if (err.code === "conflict") {
          try {
            const fresh = await api("/api/leads/" + encodeURIComponent(state.lead.id));
            state.lead = fresh.lead;
            const current = document.createElement("p");
            current.textContent = [t(fresh.lead.status), fresh.lead.note].filter(Boolean).join(" · ");
            result.append(current);
          } catch {
            result.textContent = t("unavailableText");
          }
        }
      }
    }
  } finally {
    if (button) button.disabled = false;
  }
});
(async () => {
  try {
    let d = await api("/api/session");
    state.user = d.user;
    state.csrf = d.csrf;
    state.role = d.role;
    render();
    if (state.user) await loadBasics();
  } catch (err) {
    state.loginError ||= errorKey(err);
    render();
  }
})();
