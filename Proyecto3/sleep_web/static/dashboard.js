"use strict";

const byId = (id) => document.getElementById(id);
const integers = new Intl.NumberFormat("es-ES", {useGrouping: "always"});
const decimals = new Intl.NumberFormat("es-ES", {maximumFractionDigits: 1});
const percent = new Intl.NumberFormat("es-ES", {style: "percent", maximumFractionDigits: 1});
const score = new Intl.NumberFormat("es-ES", {minimumFractionDigits: 3, maximumFractionDigits: 3});

async function api(path, body) {
  const options = body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body),
  };
  const response = await fetch(path, options);
  if (!response.headers.get("content-type")?.includes("application/json")) {
    throw new Error("Respuesta inesperada del servicio (" + response.status + ").");
  }
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "La solicitud no se pudo completar.");
  }
  return data;
}

function show(element, message) {
  element.textContent = message;
  element.hidden = false;
}

function renderBars(element, distribution, total) {
  element.replaceChildren();
  const categories = Object.entries(distribution).sort((a, b) => b[1] - a[1]);
  for (const [category, count] of categories) {
    const item = document.createElement("li");
    const label = document.createElement("div");
    const name = document.createElement("span");
    const value = document.createElement("span");
    const track = document.createElement("div");
    const fill = document.createElement("div");
    const share = count / total;
    label.className = "bar-label";
    name.textContent = category;
    value.textContent = integers.format(count) + " · " + percent.format(share);
    label.append(name, value);
    track.className = "bar-track";
    track.setAttribute("aria-hidden", "true");
    fill.className = "bar-fill";
    fill.style.width = (share * 100) + "%";
    track.append(fill);
    item.append(label, track);
    element.append(item);
  }
}

function addTableRow(table, heading, cells) {
  const row = table.insertRow();
  const header = document.createElement("th");
  header.scope = "row";
  header.textContent = heading;
  row.append(header);
  for (const value of cells) {
    row.insertCell().textContent = value;
  }
}

async function loadHealth() {
  const status = byId("health");
  try {
    const health = await api("/health");
    status.dataset.state = health.status;
    status.textContent = "Servicio operativo · IA " + health.ai_provider;
  } catch {
    status.dataset.state = "error";
    status.textContent = "Servicio no disponible";
  }
}

async function loadDataset() {
  const data = await api("/api/dataset");
  byId("total-rows").textContent = integers.format(data.rows);
  byId("total-features").textContent = integers.format(data.features);
  byId("median-phone").textContent = decimals.format(data.median_phone_minutes) + " min";
  renderBars(byId("distribution"), data.distribution, data.rows);
}

async function loadMetrics() {
  const metrics = await api("/api/model");
  byId("evaluation-caption").textContent = "Random Forest frente a la clase mayoritaria · " +
    integers.format(metrics.test_rows) + " registros en el conjunto de prueba.";
  for (const [label, result] of [
    ["Clase mayoritaria", metrics.baseline_majority],
    ["Random Forest", metrics.random_forest],
  ]) {
    addTableRow(byId("metrics"), label, [score.format(result.accuracy), score.format(result.f1_macro)]);
  }
  for (const [category, result] of Object.entries(metrics.random_forest.report_by_class)) {
    if (typeof result === "object" && !category.endsWith(" avg")) {
      addTableRow(byId("per-class"), category, [
        score.format(result.precision), score.format(result.recall),
        score.format(result["f1-score"]), integers.format(result.support),
      ]);
    }
  }
}

const predictionForm = byId("prediction-form");
const predictionResult = byId("prediction-result");
const predictionButtons = [...predictionForm.querySelectorAll("button")];

async function runPredictionAction(action, pending) {
  predictionButtons.forEach((button) => { button.disabled = true; });
  show(predictionResult, pending);
  try {
    await action();
  } catch (error) {
    show(predictionResult, error.message);
  } finally {
    predictionButtons.forEach((button) => { button.disabled = false; });
  }
}

byId("load-example").addEventListener("click", () => {
  runPredictionAction(async () => {
    const example = await api("/api/example");
    for (const [field, value] of Object.entries(example)) {
      predictionForm.elements.namedItem(field).value = String(value);
    }
    show(predictionResult, "Ejemplo cargado. Ya puedes predecir la categoría.");
  }, "Cargando ejemplo…");
});

predictionForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const values = {};
  for (const [field, value] of new FormData(predictionForm)) {
    const control = predictionForm.elements.namedItem(field);
    values[field] = control.type === "number" || field === "blue_light_filter_active" ? Number(value) : value;
  }
  runPredictionAction(async () => {
    const result = await api("/api/predict", values);
    show(predictionResult, "Categoría estimada: " + result.category);
  }, "Calculando predicción…");
});

byId("batch-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.currentTarget.querySelector("button");
  const status = byId("batch-status");
  const result = byId("batch-result");
  result.hidden = true;
  button.disabled = true;
  show(status, "Analizando la muestra…");
  try {
    const data = await api("/api/analyze", {limit: Number(byId("limit").value)});
    renderBars(byId("batch-distribution"), data.predictions_by_category, data.rows_predicted);
    show(status, integers.format(data.rows_predicted) + " predicciones generadas.");
    const label = data.fallback ? "Servicio de IA no disponible. " : "";
    byId("batch-summary").textContent = label + data.ai_summary.text;
    result.hidden = false;
  } catch (error) {
    show(status, error.message);
  } finally {
    button.disabled = false;
  }
});

loadHealth();
Promise.allSettled([loadDataset(), loadMetrics()]).then((results) => {
  const labels = ["los datos del estudio", "la evaluación del modelo"];
  const failures = labels.filter((_, index) => results[index].status === "rejected");
  if (failures.length) {
    show(byId("load-error"), "No se pudo cargar " + failures.join(" ni ") + ". Recarga para reintentar.");
  }
});
