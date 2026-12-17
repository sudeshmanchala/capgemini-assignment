const isLocal = ["127.0.0.1", "localhost"].includes(window.location.hostname) && window.location.port === "8000";
const svc = (port, prefix) => (isLocal ? `http://127.0.0.1:${port}` : prefix);

const URLS = {
  auth: svc(8001, "/auth"),
  users: svc(8002, "/users"),
  restaurants: svc(8003, "/restaurants"),
  menu: svc(8004, "/menu"),
  search: svc(8005, "/search"),
  cart: svc(8006, "/cart"),
  coupons: svc(8007, "/coupons"),
  orders: svc(8008, "/orders"),
  delivery: svc(8010, "/deliveries"),
  reviews: svc(8011, "/reviews"),
  notifs: svc(8012, "/notifications"),
};

function getSession() {
  return {
    userId: localStorage.getItem("qb_userId") || "",
    userName: localStorage.getItem("qb_userName") || "",
    token: localStorage.getItem("qb_token") || "",
  };
}
function setSession(p) {
  if (p.userId !== undefined) localStorage.setItem("qb_userId", p.userId);
  if (p.userName !== undefined) localStorage.setItem("qb_userName", p.userName);
  if (p.token !== undefined) localStorage.setItem("qb_token", p.token);
}
function logout() { localStorage.clear(); window.location.href = "login.html"; }
function requireAuth() {
  const s = getSession();
  if (!s.userId) { window.location.href = "login.html"; return null; }
  return s;
}
async function api(url, opts = {}) {
  const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}
function toast(msg, isErr = false) {
  let el = document.getElementById("toast");
  if (!el) { el = document.createElement("div"); el.id = "toast"; el.className = "toast"; document.body.appendChild(el); }
  el.textContent = msg;
  el.style.borderLeftColor = isErr ? "#ef4444" : "#10b981";
  el.style.display = "block";
  setTimeout(() => { el.style.display = "none"; }, 3000);
}
function renderNavbar(active) {
  const s = getSession();
  const nav = document.getElementById("navbar");
  if (!nav) return;
  nav.innerHTML = `
    <div class="nav-left">
      <a href="restaurants.html" class="brand">QUICKBITE</a>
      <nav class="nav-links">
        <a href="restaurants.html" class="${active === "restaurants" ? "active" : ""}">Restaurants</a>
        <a href="cart.html" class="${active === "cart" ? "active" : ""}">Cart &amp; Checkout</a>
        <a href="orders.html" class="${active === "orders" ? "active" : ""}">Orders &amp; Delivery</a>
        <a href="reviews.html" class="${active === "reviews" ? "active" : ""}">Reviews</a>
        <a href="notifications.html" class="${active === "notifications" ? "active" : ""}">Notifications</a>
      </nav>
    </div>
    <div class="nav-right">
      <span class="pill">${s.userName || s.userId}</span>
      <button class="secondary sm" onclick="logout()">Logout</button>
    </div>`;
}
