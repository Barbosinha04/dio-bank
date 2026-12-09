// DIO Bank: front-end em JavaScript puro que conversa com a API Flask via fetch + JWT.

const state = {
  token: localStorage.getItem("token"),
  user: null,
  roles: [],
};

const $ = (selector) => document.querySelector(selector);

// ---------- API ----------

async function api(path, { method = "GET", body } = {}) {
  const headers = {};
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const data = response.status === 204 ? null : await response.json().catch(() => null);

  if (response.status === 401 && path !== "/auth/login") {
    logout();
    throw new Error(data?.message || "Sessão expirada.");
  }
  if (!response.ok) {
    throw new Error(data?.message || `Erro ${response.status}`);
  }
  return data;
}

// ---------- Utilidades de tela ----------

let toastTimer;
function toast(message, isError = false) {
  const el = $("#toast");
  el.textContent = message;
  el.classList.toggle("is-error", isError);
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el.hidden = true), 3000);
}

function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children);
  return node;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

async function withBusy(button, task) {
  button.disabled = true;
  try {
    await task();
  } catch (error) {
    toast(error.message, true);
  } finally {
    button.disabled = false;
  }
}

const isAdmin = () => state.user?.role.name === "admin";

const dateFormat = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });

function roleBadge(role) {
  return el("span", {
    className: `badge${role.name === "admin" ? " badge-admin" : ""}`,
    textContent: role.name,
  });
}

// ---------- Sessão ----------

async function login(username, password) {
  const data = await api("/auth/login", { method: "POST", body: { username, password } });
  state.token = data.access_token;
  localStorage.setItem("token", state.token);
  await start();
}

function logout() {
  state.token = null;
  state.user = null;
  localStorage.removeItem("token");
  $("#app-view").hidden = true;
  $("#login-view").hidden = false;
}

async function start() {
  state.user = await api("/auth/me");
  state.roles = (await api("/roles/")).roles;

  $("#session-name").textContent = state.user.username;
  const badge = $("#session-role");
  badge.textContent = state.user.role.name;
  badge.className = `badge${isAdmin() ? " badge-admin" : ""}`;

  document.querySelectorAll("[data-admin-only]").forEach((node) => (node.hidden = !isAdmin()));
  document.querySelectorAll(".role-select").forEach((select) => {
    select.replaceChildren(
      ...state.roles.map((role) => el("option", { value: role.id, textContent: role.name }))
    );
  });

  $("#login-view").hidden = true;
  $("#app-view").hidden = false;
  showTab("posts");
}

function showTab(name) {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.classList.toggle("is-active", tab.dataset.tab === name);
  });
  $("#posts-tab").hidden = name !== "posts";
  $("#users-tab").hidden = name !== "users";
  if (name === "posts") loadPosts();
  if (name === "users") loadUsers();
}

// ---------- Posts ----------

async function loadPosts() {
  try {
    const { posts } = await api("/posts/");
    renderPosts(posts);
  } catch (error) {
    toast(error.message, true);
  }
}

function renderPosts(posts) {
  const list = $("#post-list");
  if (posts.length === 0) {
    list.replaceChildren(el("div", { className: "card empty", textContent: "Nenhum post ainda. Que tal escrever o primeiro?" }));
    return;
  }

  list.replaceChildren(
    ...posts.map((post) => {
      const canEdit = post.author.id === state.user.id || isAdmin();
      const actions = el("div", { className: "post-actions" });
      if (canEdit) {
        actions.append(
          el("button", { className: "btn btn-ghost btn-sm", textContent: "Editar", onclick: () => editPost(post) }),
          el("button", { className: "btn btn-danger btn-sm", textContent: "Excluir", onclick: () => deletePost(post) })
        );
      }

      return el(
        "article",
        { className: "card" },
        el(
          "div",
          { className: "post-head" },
          el(
            "div",
            {},
            el("h3", { className: "post-title", textContent: post.title }),
            el("div", {
              className: "post-meta",
              textContent: `por ${post.author.username} · ${dateFormat.format(new Date(post.created))}`,
            })
          ),
          actions
        ),
        el("p", { className: "post-body", textContent: post.body })
      );
    })
  );
}

function editPost(post) {
  const dialog = $("#post-dialog");
  const form = $("#post-edit-form");
  // form.elements: "form.title" seria o atributo title do próprio <form>
  form.elements.title.value = post.title;
  form.elements.body.value = post.body;
  dialog.onclose = async () => {
    if (dialog.returnValue !== "save") return;
    try {
      await api(`/posts/${post.id}`, { method: "PATCH", body: formData(form) });
      toast("Post atualizado!");
      loadPosts();
    } catch (error) {
      toast(error.message, true);
    }
  };
  dialog.returnValue = "";
  dialog.showModal();
}

async function deletePost(post) {
  if (!confirm(`Excluir o post "${post.title}"?`)) return;
  try {
    await api(`/posts/${post.id}`, { method: "DELETE" });
    toast("Post excluído.");
    loadPosts();
  } catch (error) {
    toast(error.message, true);
  }
}

// ---------- Usuários ----------

async function loadUsers() {
  try {
    const { users } = await api("/users/");
    renderUsers(users);
  } catch (error) {
    toast(error.message, true);
  }
}

function renderUsers(users) {
  $("#user-rows").replaceChildren(
    ...users.map((user) => {
      const actions = el("td", { className: "row-actions" },
        el("button", { className: "btn btn-ghost btn-sm", textContent: "Editar", onclick: () => editUser(user) })
      );
      if (user.id !== state.user.id) {
        actions.append(
          el("button", { className: "btn btn-danger btn-sm", textContent: "Excluir", onclick: () => deleteUser(user) })
        );
      }
      return el(
        "tr",
        {},
        el("td", { textContent: user.id }),
        el("td", { textContent: user.username }),
        el("td", { textContent: user.email }),
        el("td", {}, roleBadge(user.role)),
        actions
      );
    })
  );
}

function editUser(user) {
  const dialog = $("#user-dialog");
  const form = $("#user-edit-form");
  form.username.value = user.username;
  form.email.value = user.email;
  form.role_id.value = user.role.id;
  form.password.value = "";
  dialog.onclose = async () => {
    if (dialog.returnValue !== "save") return;
    const body = formData(form);
    body.role_id = Number(body.role_id);
    if (!body.password) delete body.password;
    try {
      const updated = await api(`/users/${user.id}`, { method: "PATCH", body });
      toast("Usuário atualizado!");
      if (updated.id === state.user.id) await start(); // mudou o próprio perfil
      else loadUsers();
    } catch (error) {
      toast(error.message, true);
    }
  };
  dialog.returnValue = "";
  dialog.showModal();
}

async function deleteUser(user) {
  if (!confirm(`Excluir o usuário "${user.username}"? Os posts dele também serão apagados.`)) return;
  try {
    await api(`/users/${user.id}`, { method: "DELETE" });
    toast("Usuário excluído.");
    loadUsers();
  } catch (error) {
    toast(error.message, true);
  }
}

// ---------- Eventos ----------

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.target;
  const error = $("#login-error");
  error.hidden = true;
  const button = form.querySelector("button");
  button.disabled = true;
  try {
    const { username, password } = formData(form);
    await login(username, password);
    form.reset();
  } catch (err) {
    error.textContent = err.message;
    error.hidden = false;
  } finally {
    button.disabled = false;
  }
});

$("#post-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const form = event.target;
  withBusy(form.querySelector("button"), async () => {
    await api("/posts/", { method: "POST", body: formData(form) });
    form.reset();
    toast("Post publicado!");
    loadPosts();
  });
});

$("#user-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const form = event.target;
  withBusy(form.querySelector("button"), async () => {
    const body = formData(form);
    body.role_id = Number(body.role_id);
    await api("/users/", { method: "POST", body });
    form.reset();
    toast("Usuário criado!");
    loadUsers();
  });
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => showTab(tab.dataset.tab));
});

$("#logout").addEventListener("click", logout);

// ---------- Início ----------

if (state.token) {
  start().catch(logout);
} else {
  logout();
}
