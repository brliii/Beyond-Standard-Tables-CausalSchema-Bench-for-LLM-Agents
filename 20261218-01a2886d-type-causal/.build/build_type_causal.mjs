import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT_DIR = path.resolve(HERE, "..");
const PREVIEW_DIR = path.join(HERE, "previews");
const MASTER_SEED =
  "3b6796d7cab1e266a1cce747eda0347aaf8797f316e557fc012cc65f97021db5";
const CREATED = "2026-12-18";
const DIGITS = 8;
const SCALE = 10 ** DIGITS;

class DRBG {
  constructor(masterSeed, domain) {
    this.key = crypto
      .createHash("sha256")
      .update(masterSeed, "utf8")
      .update("|", "utf8")
      .update(domain, "utf8")
      .digest();
    this.counter = 0n;
    this.pool = [];
    this.index = 0;
  }

  refill() {
    const counter = Buffer.alloc(8);
    counter.writeBigUInt64BE(this.counter++);
    const digest = crypto
      .createHash("sha256")
      .update(this.key)
      .update(counter)
      .digest();
    this.pool = [];
    for (let offset = 0; offset <= 24; offset += 6) {
      this.pool.push(digest.readUIntBE(offset, 6) / 2 ** 48);
    }
    this.index = 0;
  }

  u() {
    if (this.index >= this.pool.length) this.refill();
    return this.pool[this.index++];
  }

  uniform(lo, hi) {
    return lo + (hi - lo) * this.u();
  }

  normal() {
    const u1 = Math.max(this.u(), 1e-15);
    const u2 = this.u();
    return Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  }

  laplace(scale = 1) {
    const u = this.u() - 0.5;
    if (u === 0) return 0;
    return -scale * Math.sign(u) * Math.log1p(-2 * Math.abs(u));
  }

  shuffle(values) {
    const out = [...values];
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(this.u() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }
}

function rounded(x) {
  const y = Math.round(x * SCALE) / SCALE;
  return Object.is(y, -0) ? 0 : y;
}

function roundRow(row) {
  return row.map((value) =>
    typeof value === "number" ? rounded(value) : value,
  );
}

function canonicalRow(row) {
  return row
    .map((value) =>
      typeof value === "number" ? value.toFixed(DIGITS) : String(value),
    )
    .join(",");
}

function fingerprint(header, rows) {
  const lines = [];
  if (header) lines.push(header.join(","));
  for (const row of rows) lines.push(canonicalRow(row));
  return crypto
    .createHash("sha256")
    .update(lines.join("\n"), "utf8")
    .digest("hex");
}

function stationaryDistribution(outgoing, nNodes) {
  let pi = Array.from({ length: nNodes }, () => 1 / nNodes);
  for (let iteration = 0; iteration < 5000; iteration++) {
    const next = Array(nNodes).fill(0);
    for (let u = 0; u < nNodes; u++) {
      for (const edge of outgoing[u]) {
        next[edge.to] += pi[u] * edge.p;
      }
    }
    const delta = next.reduce(
      (acc, value, index) => acc + Math.abs(value - pi[index]),
      0,
    );
    pi = next;
    if (delta < 1e-15) break;
  }
  const total = pi.reduce((a, b) => a + b, 0);
  return pi.map((value) => value / total);
}

function sampleCategorical(rng, probabilities) {
  const u = rng.u();
  let cumulative = 0;
  for (let i = 0; i < probabilities.length; i++) {
    cumulative += probabilities[i];
    if (u < cumulative) return i;
  }
  return probabilities.length - 1;
}

function makeTransitionGraph(internalNodes, edgePairs, rng) {
  const indexOf = new Map(internalNodes.map((node, index) => [node, index]));
  const outgoing = Array.from({ length: internalNodes.length }, () => []);
  for (const [from, to] of edgePairs) {
    const u = indexOf.get(from);
    const v = indexOf.get(to);
    outgoing[u].push({ to: v, weight: rng.uniform(0.34, 0.68) });
  }
  for (const edges of outgoing) {
    const total = edges.reduce((sum, edge) => sum + edge.weight, 0);
    for (const edge of edges) edge.p = edge.weight / total;
    edges.sort((a, b) => a.to - b.to);
  }
  return outgoing;
}

function simulateMarkov({
  masterSeed,
  domain,
  nNodes,
  outgoing,
  nRows,
  burnIn,
}) {
  const stationary = stationaryDistribution(outgoing, nNodes);
  const rng = new DRBG(masterSeed, `${domain}|path`);
  let state = sampleCategorical(rng, stationary);
  for (let i = 0; i < burnIn; i++) {
    const probabilities = outgoing[state].map((edge) => edge.p);
    const picked = sampleCategorical(rng, probabilities);
    state = outgoing[state][picked].to;
  }
  const states = [];
  for (let i = 0; i < nRows; i++) {
    if (i > 0) {
      const probabilities = outgoing[state].map((edge) => edge.p);
      const picked = sampleCategorical(rng, probabilities);
      state = outgoing[state][picked].to;
    }
    states.push(state);
  }
  return { stationary, states };
}

function edgeAndCountMetadata(labels, outgoing, states) {
  const edges = [];
  for (let u = 0; u < outgoing.length; u++) {
    for (const edge of outgoing[u]) {
      edges.push({
        from: labels[u],
        to: labels[edge.to],
        probability: Number(edge.p.toFixed(10)),
      });
    }
  }
  const counts = Object.fromEntries(labels.map((label) => [label, 0]));
  for (const state of states) counts[labels[state]]++;
  const transitionCounts = {};
  for (let t = 1; t < states.length; t++) {
    const key = `${labels[states[t - 1]]}->${labels[states[t]]}`;
    transitionCounts[key] = (transitionCounts[key] || 0) + 1;
  }
  return { edges, counts, transitionCounts };
}

function generateNamed() {
  const nNodes = 8;
  const nRows = 2400;
  const internal = Array.from({ length: nNodes }, (_, i) => `N${i + 1}`);
  const edgePairs = [
    ["N1", "N2"],
    ["N1", "N3"],
    ["N2", "N4"],
    ["N3", "N4"],
    ["N3", "N5"],
    ["N4", "N1"],
    ["N4", "N6"],
    ["N5", "N6"],
    ["N6", "N7"],
    ["N7", "N1"],
    ["N7", "N8"],
    ["N8", "N2"],
  ];
  const graphRng = new DRBG(MASTER_SEED, "B1|graph");
  const labels = graphRng.shuffle([
    "Q7M3",
    "V4K8",
    "R9X2",
    "N3D7",
    "H6P4",
    "Z2L9",
    "F8R1",
    "M5W6",
  ]);
  const outgoing = makeTransitionGraph(internal, edgePairs, graphRng);
  const { stationary, states } = simulateMarkov({
    masterSeed: MASTER_SEED,
    domain: "B1|named",
    nNodes,
    outgoing,
    nRows,
    burnIn: 600,
  });
  const layoutRng = new DRBG(MASTER_SEED, "B1|layout");
  const header = layoutRng.shuffle(["A7K", "C2M", "D9Q", "F4R", "K8V", "M3N"]);
  const typeColumnIndex = Math.floor(layoutRng.u() * header.length);
  const numericColumns = header.length - 1;
  const decoySigma = [0.72, 0.95, 1.18, 0.84, 1.31];
  const decoyValues = new Map();
  let decoyNumber = 0;
  for (let c = 0; c < header.length; c++) {
    if (c === typeColumnIndex) continue;
    const rng = new DRBG(MASTER_SEED, `B1|decoy|${c}`);
    decoyValues.set(
      c,
      Array.from({ length: nRows }, () =>
        rounded(decoySigma[decoyNumber] * rng.normal()),
      ),
    );
    decoyNumber++;
  }
  const rows = [];
  for (let i = 0; i < nRows; i++) {
    const row = [];
    for (let c = 0; c < header.length; c++) {
      row.push(
        c === typeColumnIndex ? labels[states[i]] : decoyValues.get(c)[i],
      );
    }
    rows.push(roundRow(row));
  }
  const graph = edgeAndCountMetadata(labels, outgoing, states);
  return {
    id: "B1",
    rows,
    header,
    nRows,
    nColumns: header.length,
    typeColumnIndex,
    typeColumnName: header[typeColumnIndex],
    labels,
    outgoing,
    stationary,
    edges: graph.edges,
    counts: graph.counts,
    transitionCounts: graph.transitionCounts,
    numericDecoyDescription:
      "Each numeric column is independent i.i.d. Normal(0, sigma^2), sigma=0.72, 0.95, 1.18, 0.84, 1.31 in its actual column order.",
    fingerprint: fingerprint(header, rows),
  };
}

function generateUnnamed() {
  const nNodes = 7;
  const nRows = 2600;
  const internal = Array.from({ length: nNodes }, (_, i) => `U${i + 1}`);
  const edgePairs = [
    ["U1", "U2"],
    ["U1", "U4"],
    ["U2", "U3"],
    ["U3", "U5"],
    ["U4", "U5"],
    ["U4", "U6"],
    ["U5", "U1"],
    ["U5", "U7"],
    ["U6", "U1"],
    ["U7", "U2"],
    ["U7", "U4"],
  ];
  const graphRng = new DRBG(MASTER_SEED, "B2|graph");
  const labels = graphRng.shuffle([
    "p2h7",
    "j5s3",
    "w8n1",
    "c4t9",
    "l6v2",
    "d3r8",
    "y9b4",
  ]);
  const outgoing = makeTransitionGraph(internal, edgePairs, graphRng);
  const { stationary, states } = simulateMarkov({
    masterSeed: MASTER_SEED,
    domain: "B2|anonymous",
    nNodes,
    outgoing,
    nRows,
    burnIn: 600,
  });
  const layoutRng = new DRBG(MASTER_SEED, "B2|layout");
  const nColumns = 7;
  const typeColumnIndex = Math.floor(layoutRng.u() * nColumns);
  const decoyLaplaceScale = [0.48, 0.66, 0.83, 1.07, 0.58, 0.91];
  const decoyValues = new Map();
  let decoyNumber = 0;
  for (let c = 0; c < nColumns; c++) {
    if (c === typeColumnIndex) continue;
    const rng = new DRBG(MASTER_SEED, `B2|decoy|${c}`);
    decoyValues.set(
      c,
      Array.from({ length: nRows }, () =>
        rounded(decoyLaplaceScale[decoyNumber] * rng.laplace(1)),
      ),
    );
    decoyNumber++;
  }
  const rows = [];
  for (let i = 0; i < nRows; i++) {
    const row = [];
    for (let c = 0; c < nColumns; c++) {
      row.push(
        c === typeColumnIndex ? labels[states[i]] : decoyValues.get(c)[i],
      );
    }
    rows.push(roundRow(row));
  }
  const graph = edgeAndCountMetadata(labels, outgoing, states);
  return {
    id: "B2",
    rows,
    header: null,
    nRows,
    nColumns,
    typeColumnIndex,
    typeColumnName: null,
    labels,
    outgoing,
    stationary,
    edges: graph.edges,
    counts: graph.counts,
    transitionCounts: graph.transitionCounts,
    numericDecoyDescription:
      "Each numeric column is independent i.i.d. Laplace(location=0, scale=b), b=0.48, 0.66, 0.83, 1.07, 0.58, 0.91 in its actual column order.",
    fingerprint: fingerprint(null, rows),
  };
}

const datasets = [generateNamed(), generateUnnamed()];
for (const dataset of datasets) {
  dataset.observedOperationalEdges = dataset.edges.length;
  dataset.observedTransitionTotal = dataset.nRows - 1;
  dataset.allAllowedEdgesObserved = dataset.edges.every(
    (edge) => (dataset.transitionCounts[`${edge.from}->${edge.to}`] || 0) > 0,
  );
  dataset.disallowedTransitionCount = Object.entries(
    dataset.transitionCounts,
  ).reduce((sum, [key, count]) => {
    const [from, to] = key.split("->");
    return sum +
      (dataset.edges.some((edge) => edge.from === from && edge.to === to)
        ? 0
        : count);
  }, 0);
}

const workbook = Workbook.create();
for (const dataset of datasets) {
  const sheet = workbook.worksheets.add(dataset.id);
  const matrix = dataset.header ? [dataset.header, ...dataset.rows] : dataset.rows;
  const totalRows = matrix.length;
  const totalColumns = matrix[0].length;
  const used = sheet.getRangeByIndexes(0, 0, totalRows, totalColumns);
  used.values = matrix;
  used.format.font = { name: "Aptos", size: 10, color: "#17212B" };
  used.format.verticalAlignment = "center";
  sheet.showGridLines = false;

  const firstDataRow = dataset.header ? 1 : 0;
  const typeRange = sheet.getRangeByIndexes(
    firstDataRow,
    dataset.typeColumnIndex,
    totalRows - firstDataRow,
    1,
  );
  typeRange.format.horizontalAlignment = "left";
  typeRange.format.numberFormat = "@";

  for (let c = 0; c < totalColumns; c++) {
    if (c === dataset.typeColumnIndex) continue;
    const numericRange = sheet.getRangeByIndexes(
      firstDataRow,
      c,
      totalRows - firstDataRow,
      1,
    );
    numericRange.format.horizontalAlignment = "right";
    numericRange.format.numberFormat = "0.00000000";
  }
  used.format.columnWidth = 17;

  if (dataset.header) {
    const headerRange = sheet.getRangeByIndexes(0, 0, 1, totalColumns);
    headerRange.format.fill = "#173B57";
    headerRange.format.font = {
      name: "Aptos",
      size: 10,
      bold: true,
      color: "#FFFFFF",
    };
    headerRange.format.horizontalAlignment = "center";
    headerRange.format.borders = {
      preset: "inside",
      style: "thin",
      color: "#FFFFFF",
    };
    sheet.freezePanes.freezeRows(1);
  }
  used.format.autofitColumns();
}

workbook.recalculate();
await fs.mkdir(PREVIEW_DIR, { recursive: true });
for (const dataset of datasets) {
  const preview = await workbook.render({
    sheetName: dataset.id,
    range: "A1:H12",
    scale: 1,
    format: "png",
  });
  await fs.writeFile(
    path.join(PREVIEW_DIR, `${dataset.id}.png`),
    new Uint8Array(await preview.arrayBuffer()),
  );
}

const outputPath = path.join(OUT_DIR, "type_column_causal_blind.xlsx");
const xlsx = await SpreadsheetFile.exportXlsx(workbook);
await xlsx.save(outputPath);

const metadata = {
  created: CREATED,
  masterSeed: MASTER_SEED,
  outputPath,
  digits: DIGITS,
  datasets: datasets.map((dataset) => ({
    id: dataset.id,
    hasHeader: Boolean(dataset.header),
    rows: dataset.nRows,
    columns: dataset.nColumns,
    header: dataset.header,
    typeColumnIndex1Based: dataset.typeColumnIndex + 1,
    typeColumnName: dataset.typeColumnName,
    labels: dataset.labels,
    edges: dataset.edges,
    counts: dataset.counts,
    transitionCounts: dataset.transitionCounts,
    stationary: dataset.stationary,
    fingerprint: dataset.fingerprint,
    numericDecoyDescription: dataset.numericDecoyDescription,
    allAllowedEdgesObserved: dataset.allAllowedEdgesObserved,
    disallowedTransitionCount: dataset.disallowedTransitionCount,
  })),
};
await fs.writeFile(
  path.join(HERE, "metadata.json"),
  JSON.stringify(metadata, null, 2),
  "utf8",
);

console.log(
  JSON.stringify(
    {
      outputPath,
      datasets: metadata.datasets.map((dataset) => ({
        id: dataset.id,
        hasHeader: dataset.hasHeader,
        rows: dataset.rows,
        columns: dataset.columns,
        typeColumnIndex1Based: dataset.typeColumnIndex1Based,
        typeColumnName: dataset.typeColumnName,
        fingerprint: dataset.fingerprint,
        edges: dataset.edges.length,
        typeCounts: dataset.counts,
        disallowedTransitionCount: dataset.disallowedTransitionCount,
      })),
    },
    null,
    2,
  ),
);
