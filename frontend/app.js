// All API calls use relative paths like /api/orders.
// CloudFront sends /api/* to the load balancer, so the page and the API share one address.
const STATUSES = ["placed", "packed", "shipped", "delivered"];

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || `Request failed (${response.status})`);
  }
  return data;
}

function showMessage(id, text, isError = false) {
  const element = document.getElementById(id);
  element.textContent = text;
  element.className = isError ? "message error" : "message";
}

async function checkHealth() {
  const status = document.getElementById("status");
  try {
    const data = await api("/api/health");
    status.textContent = `API online · version ${String(data.version).slice(0, 7)}`;
  } catch {
    status.textContent = "API not reachable";
  }
}

async function loadOrders() {
  const body = document.getElementById("orders");
  try {
    const data = await api("/api/orders");
    document.getElementById("served-by").textContent = `Served by container: ${data.served_by}`;
    body.replaceChildren();
    for (const order of data.orders) {
      body.appendChild(orderRow(order));
    }
  } catch (error) {
    document.getElementById("served-by").textContent = error.message;
  }
}

function orderRow(order) {
  const row = document.createElement("tr");
  for (const value of [order.item, order.quantity, order.status, new Date(order.updated_at).toLocaleString()]) {
    const cell = document.createElement("td");
    cell.textContent = value; // textContent (not innerHTML) so user input can never run as code
    row.appendChild(cell);
  }

  const actionCell = document.createElement("td");
  const next = STATUSES[STATUSES.indexOf(order.status) + 1];
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = next ? `Mark ${next}` : "Done";
  button.disabled = !next;
  button.addEventListener("click", () => advance(order.id, next));
  actionCell.appendChild(button);
  row.appendChild(actionCell);
  return row;
}

async function advance(id, status) {
  try {
    await api(`/api/orders/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    loadOrders();
  } catch (error) {
    alert(error.message);
  }
}

document.getElementById("order-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const item = document.getElementById("item").value;
  const quantity = Number(document.getElementById("quantity").value);
  try {
    const order = await api("/api/orders", {
      method: "POST",
      body: JSON.stringify({ item, quantity }),
    });
    showMessage("order-message", `Order placed! ID: ${order.id}`);
    event.target.reset();
    loadOrders();
  } catch (error) {
    showMessage("order-message", error.message, true);
  }
});

document.getElementById("track-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = document.getElementById("order-id").value.trim();
  try {
    const data = await api(`/api/orders/${encodeURIComponent(id)}`);
    showMessage("track-message", `${data.order.item} × ${data.order.quantity}: ${data.order.status}`);
  } catch (error) {
    showMessage("track-message", error.message, true);
  }
});

document.getElementById("refresh").addEventListener("click", loadOrders);

checkHealth();
loadOrders();