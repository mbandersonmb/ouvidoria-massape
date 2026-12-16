// Endereço da API. Ao publicar o back-end, troque pelo endereço público.
const API_URL = "http://localhost:5000/api";

const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtData = d => new Date(d.replace(" ", "T") + "Z").toLocaleDateString("pt-BR");

const sessao = {
  get token() { return localStorage.getItem("token"); },
  get usuario() { try { return JSON.parse(localStorage.getItem("usuario")); } catch { return null; } },
  salvar(token, usuario) { localStorage.setItem("token", token); localStorage.setItem("usuario", JSON.stringify(usuario)); },
  limpar() { localStorage.removeItem("token"); localStorage.removeItem("usuario"); },
  sair() { this.limpar(); location.href = "index.html"; },
};

async function api(caminho, { metodo = "GET", corpo } = {}) {
  const cab = { "Content-Type": "application/json" };
  if (sessao.token) cab.Authorization = "Bearer " + sessao.token;
  let r;
  try {
    r = await fetch(API_URL + caminho, { method: metodo, headers: cab, body: corpo ? JSON.stringify(corpo) : undefined });
  } catch {
    throw new Error("Não foi possível conectar ao servidor. Verifique se a API está rodando.");
  }
  const dados = await r.json().catch(() => ({}));
  if (!r.ok) {
    if (r.status === 401 && sessao.token) sessao.limpar(); // sessão expirada
    const e = new Error(dados.erro || "Erro inesperado."); e.status = r.status; throw e;
  }
  return dados;
}

const PAGINAS = [
  ["index.html", "Início"], ["nova-denuncia.html", "Nova denúncia"],
  ["ranking-secretarias.html", "Secretarias e ranking"], ["resolvidos.html", "Resolvidos"],
];

function montarCabecalho() {
  const atual = location.pathname.split("/").pop() || "index.html";
  const u = sessao.usuario;
  $("#topo").innerHTML = `<div class="container">
    <a class="marca" href="index.html"><img class="brasao" src="img/brasao.png" alt=""><span>Ouvidoria de Massapê<small>Prefeitura Municipal</small></span></a>
    <button class="btn-menu" aria-expanded="false" aria-controls="menu">Menu</button>
    <div class="conta">${u ? `<span>Olá, ${esc(u.nome.split(" ")[0])}</span><button class="btn sec" id="sair">Sair</button>` : `<a class="btn" href="cadastro.html">Entrar ou cadastrar</a>`}</div>
    <nav class="menu" id="menu">${PAGINAS.concat(u && u.tipo_perfil === "admin" ? [["admin.html", "Área da Prefeitura"], ["relatorio.html", "Relatório"]] : []).map(([h, t]) => `<a href="${h}" ${h === atual ? 'class="ativa" aria-current="page"' : ""}>${t}</a>`).join("")}</nav></div>`;
  const bt = $(".btn-menu");
  bt.onclick = () => { const a = $("#menu").classList.toggle("aberto"); bt.setAttribute("aria-expanded", a); };
  if (u) $("#sair").onclick = () => sessao.sair();
  $("#rodape").innerHTML = `<div class="container">Ouvidoria Pública Digital de Massapê — Ceará. Projeto acadêmico de Análise e Desenvolvimento de Sistemas. · <a href="admin.html">Acesso da Prefeitura</a></div>`;
}
document.addEventListener("DOMContentLoaded", montarCabecalho);

// ---------- utilitários compartilhados pelas páginas ----------
const API_ORIGEM = API_URL.replace(/\/api$/, "");
const foto = u => (u && u.startsWith("/") ? API_ORIGEM + u : u); // fotos enviadas vêm como /uploads/...
const classeStatus = s => (s === "Em Andamento" ? "Andamento" : s);

async function enviarFoto(arquivo) {
  if (!["image/jpeg", "image/png", "image/webp"].includes(arquivo.type)) throw new Error("Use uma foto JPG, PNG ou WEBP.");
  if (arquivo.size > 5 * 1024 * 1024) throw new Error("A foto pode ter no máximo 5 MB.");
  const fd = new FormData(); fd.append("foto", arquivo);
  let r;
  try { r = await fetch(API_URL + "/uploads", { method: "POST", headers: { Authorization: "Bearer " + sessao.token }, body: fd }); }
  catch { throw new Error("Não foi possível enviar a foto. Verifique a conexão."); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.erro || "Falha ao enviar a foto.");
  return d.url;
}

function previaFoto(input, alvo) {
  const f = input.files[0];
  alvo.innerHTML = f ? `<img src="${URL.createObjectURL(f)}" alt="Prévia da foto escolhida">` : "";
}

function validarForm(form, regras) {
  let ok = true;
  for (const [nome, regra] of Object.entries(regras)) {
    const campo = form.elements[nome], msg = regra(campo.value);
    campo.setAttribute("aria-invalid", !!msg);
    campo.nextElementSibling.textContent = msg;
    if (msg && ok) { campo.focus(); ok = false; }
  }
  return ok;
}

function mostrarAviso(form, texto, tipo) {
  const m = form.querySelector(".msg"); m.hidden = !texto; m.textContent = texto; m.className = "msg " + tipo;
}

function cartaoDenuncia(d) {
  const img = d.foto_url ? `<img src="${esc(foto(d.foto_url))}" alt="Foto da denúncia: ${esc(d.titulo)}" loading="lazy">` : `<div class="sem-foto">Sem foto</div>`;
  return `<article class="cartao">${img}<div class="corpo">
    <span class="selo ${classeStatus(d.status)}">${esc(d.status)}</span><h3>${esc(d.titulo)}</h3>
    <div class="meta">${esc(d.bairro)} · ${esc(d.sigla)} · por ${esc(d.autor)}</div>
    <button class="apoio ${d.eu_apoiei ? "ativo" : ""}" data-id="${d.id_denuncia}" aria-pressed="${d.eu_apoiei}">
      Eu também sofro com isso <span class="n">${d.total_apoios}</span></button></div></article>`;
}

function ligarApoios(aoMudar) {
  document.addEventListener("click", async ev => {
    const b = ev.target.closest(".apoio");
    if (!b) return;
    if (!sessao.token) return (location.href = "cadastro.html");
    try {
      await api(`/denuncias/${b.dataset.id}/apoio`, { metodo: b.classList.contains("ativo") ? "DELETE" : "POST" });
      if (aoMudar) aoMudar();
    } catch (e) { if (e.status === 401) location.href = "cadastro.html"; else alert(e.message); }
  });
}
