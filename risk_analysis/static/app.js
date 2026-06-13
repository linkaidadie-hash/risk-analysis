const API_BASE = "";
let token = localStorage.getItem("risk_token");
let username = localStorage.getItem("risk_username");

function showMessage(msg, type = "error") {
    const el = document.getElementById("message") || document.createElement("div");
    el.id = "message";
    el.className = type;
    el.textContent = msg;
    el.style.display = "block";
    const form = document.querySelector("form");
    if (form) form.parentNode.insertBefore(el, form);
}

function showLogin() {
    document.getElementById("loginForm").style.display = "block";
    document.getElementById("registerForm").style.display = "none";
}
function showRegister() {
    document.getElementById("loginForm").style.display = "none";
    document.getElementById("registerForm").style.display = "block";
}

async function api(path, options = {}) {
    const headers = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const res = await fetch(API_BASE + path, { ...options, headers: { ...headers, ...options.headers } });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "请求失败");
    return data;
}

document.getElementById("loginForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
        const data = await api("/api/login", {
            method: "POST",
            body: JSON.stringify({
                username: document.getElementById("username").value,
                password: document.getElementById("password").value,
            }),
        });
        token = data.token;
        username = data.username;
        localStorage.setItem("risk_token", token);
        localStorage.setItem("risk_username", username);
        window.location.href = "/dashboard.html";
    } catch (err) {
        showMessage(err.message);
    }
});

document.getElementById("registerForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
        const data = await api("/api/register", {
            method: "POST",
            body: JSON.stringify({
                username: document.getElementById("regUsername").value,
                password: document.getElementById("regPassword").value,
            }),
        });
        token = data.token;
        username = data.username;
        localStorage.setItem("risk_token", token);
        localStorage.setItem("risk_username", username);
        window.location.href = "/dashboard.html";
    } catch (err) {
        showMessage(err.message);
    }
});

async function logout() {
    try { await api("/api/logout", { method: "POST" }); } catch {}
    token = null;
    username = null;
    localStorage.removeItem("risk_token");
    localStorage.removeItem("risk_username");
    window.location.href = "/";
}

async function loadStats() {
    try {
        const data = await api("/api/stats");
        const s = document.getElementById("stats");
        if (s) s.innerHTML = `
            <div class="stat-card"><div class="label">总报告数</div><div class="value">${data.total_reports}</div></div>
            <div class="stat-card"><div class="label">成功分析</div><div class="value">${data.success_reports}</div></div>
            <div class="stat-card"><div class="label">最近活动</div><div class="value" style="font-size:16px">${data.last_activity ? data.last_activity.slice(0,10) : "无"}</div></div>
        `;
        if (username) document.getElementById("username").textContent = username;
    } catch {}
}

document.getElementById("uploadForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fileInput = document.getElementById("fileInput");
    const resultEl = document.getElementById("uploadResult");
    resultEl.innerHTML = "⏳ 上传分析中...";
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    try {
        const data = await api("/api/upload", { method: "POST", body: formData });
        const r = data.result;
        resultEl.innerHTML = `
            <table>
                <tr><th>风险等级</th><td>${r.risk_level}</td></tr>
                <tr><th>风险分值</th><td>${r.risk_score}</td></tr>
                <tr><th>建议额度</th><td>¥${(r.recommendation?.recommended_amount || 0).toLocaleString()}</td></tr>
                <tr><th>决策</th><td>${r.recommendation?.decision || "未知"}</td></tr>
            </table>
        `;
    } catch (err) {
        resultEl.innerHTML = `<div style="color:red">分析失败: ${err.message}</div>`;
    }
});

async function loadReports() {
    try {
        const data = await api("/api/reports?page_size=50");
        const el = document.getElementById("reportList");
        if (!el) return;
        if (!data.reports || data.reports.length === 0) {
            el.innerHTML = "<p>暂无报告，上传流水文件开始分析</p>";
            return;
        }
        el.innerHTML = `<table><tr><th>文件名</th><th>状态</th><th>时间</th></tr>
            ${data.reports.map(r => `
                <tr>
                    <td>${r.original_filename}</td>
                    <td><span class="badge ${r.status}">${r.status}</span></td>
                    <td>${r.created_at?.slice(0, 10)}</td>
                </tr>
            `).join("")}
        </table>`;
    } catch (err) {
        document.getElementById("reportList").innerHTML = `<p style="color:red">加载失败: ${err.message}</p>`;
    }
}

// Init pages
if (window.location.pathname === "/dashboard.html") {
    if (!token) { window.location.href = "/"; }
    else { loadStats(); }
}
if (window.location.pathname === "/report.html") {
    if (!token) { window.location.href = "/"; }
    else { loadReports(); }
}
if (window.location.pathname === "/") {
    if (token) { window.location.href = "/dashboard.html"; }
}