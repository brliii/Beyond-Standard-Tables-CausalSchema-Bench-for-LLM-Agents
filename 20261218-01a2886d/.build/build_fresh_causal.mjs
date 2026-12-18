import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT_DIR = path.resolve(HERE, "..");
const PREVIEW_DIR = path.join(HERE, "previews");
const MASTER_SEED =
  "993cbd2b3d39183a82369d9feff3215fb956872394da084961f2541314f048d8";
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

  centeredExp(scale = 1) {
    const u = Math.min(Math.max(this.u(), 1e-15), 1 - 1e-15);
    return scale * (-Math.log1p(-u) - 1);
  }

  stdLaplace() {
    return this.laplace(1 / Math.SQRT2);
  }

  stdCenteredExp() {
    return this.centeredExp(1);
  }

  stdUniform() {
    return this.uniform(-Math.sqrt(3), Math.sqrt(3));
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
  return row.map(rounded);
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

function summarize(rows) {
  const columns = rows[0].length;
  const summary = [];
  for (let c = 0; c < columns; c++) {
    let sum = 0;
    let sumSq = 0;
    let min = Infinity;
    let max = -Infinity;
    for (const row of rows) {
      const x = row[c];
      sum += x;
      sumSq += x * x;
      min = Math.min(min, x);
      max = Math.max(max, x);
    }
    const mean = sum / rows.length;
    const variance = Math.max(0, sumSq / rows.length - mean * mean);
    summary.push({
      column: c + 1,
      mean: rounded(mean),
      sd: rounded(Math.sqrt(variance)),
      min: rounded(min),
      max: rounded(max),
    });
  }
  return summary;
}

function generateT1() {
  const rng = new DRBG(MASTER_SEED, "T1|nonlinear-additive-noise");
  const internal = ["A", "B", "C", "D", "E", "F"];
  const names = rng.shuffle(["Q7M", "V4K", "R9X", "N3D", "H6P", "Z2L"]);
  const nameFor = Object.fromEntries(
    internal.map((node, index) => [node, names[index]]),
  );
  const columnOrder = rng.shuffle(internal);
  const header = columnOrder.map((node) => nameFor[node]);
  const rows = [];

  for (let i = 0; i < 720; i++) {
    const A = 1.1 * rng.stdLaplace();
    const B = rng.stdCenteredExp();
    const C =
      1.15 * Math.tanh(0.8 * A) +
      (0.55 * B) / (1 + 0.15 * Math.abs(B)) +
      0.35 * Math.tanh(0.65 * A * B) +
      0.52 * rng.stdLaplace();
    const D =
      0.68 * A +
      (0.42 * A * A) / (1 + 0.18 * A * A) +
      0.38 * Math.sin(0.9 * A) +
      0.58 * rng.stdCenteredExp();
    const E =
      1.05 * Math.tanh(0.9 * C) +
      (0.52 * D) / (1 + 0.12 * Math.abs(D)) +
      0.32 * Math.tanh(0.6 * C * D) +
      0.56 * rng.stdLaplace();
    const F =
      0.78 * Math.tanh(0.85 * E) +
      (0.46 * E) / (1 + 0.12 * Math.abs(E)) +
      0.5 * Math.tanh(0.8 * B) +
      0.34 * Math.tanh(0.55 * E * B) +
      0.52 * rng.stdCenteredExp();
    const value = { A, B, C, D, E, F };
    rows.push(roundRow(columnOrder.map((node) => value[node])));
  }

  const shuffledRows = rng.shuffle(rows);
  return {
    id: "T1",
    header,
    rows: shuffledRows,
    nameFor,
    columnOrder,
    edges: [
      ["A", "C"],
      ["B", "C"],
      ["A", "D"],
      ["C", "E"],
      ["D", "E"],
      ["E", "F"],
      ["B", "F"],
    ],
  };
}

function generateT2() {
  const rng = new DRBG(MASTER_SEED, "T2|within-column-trajectories");
  const header = rng.shuffle(["F7Q", "M2V", "K8R", "T4N", "B9X", "W3H"]);
  const nStates = 420;
  const mechanisms = [
    {
      id: "M1",
      f: (x) =>
        0.82 * Math.tanh(1.15 * x) +
        (0.18 * x) / (1 + 0.12 * Math.abs(x)),
    },
    {
      id: "M2",
      f: (x) =>
        0.69 * x +
        (0.22 * Math.sin(1.35 * x)) / (1 + 0.12 * Math.abs(x)),
    },
    {
      id: "M3",
      f: (x) =>
        (0.86 * x) / (1 + 0.16 * Math.abs(x)) + 0.22 * Math.tanh(0.9 * x),
    },
    {
      id: "M4",
      f: (x) =>
        0.62 * x +
        0.27 * Math.tanh(1.6 * x) +
        0.16 * Math.cos(x) -
        0.16,
    },
    {
      id: "M5",
      f: (x) => 0.8 * Math.tanh(0.75 * x) + 0.25 * Math.sin(0.95 * x),
    },
    {
      id: "M6",
      f: (x) =>
        (0.72 * x) / (1 + 0.08 * x * x) +
        (0.24 * x) / (1 + 0.15 * Math.abs(x)),
    },
  ];
  const columns = [];
  const laneInfo = [];

  for (let j = 0; j < header.length; j++) {
    const f = mechanisms[j].f;
    let noise;
    let noiseScale;
    if (j % 3 === 0) {
      noise = () => rng.stdLaplace();
      noiseScale = 0.58;
    } else if (j % 3 === 1) {
      noise = () => rng.stdCenteredExp();
      noiseScale = 0.52;
    } else {
      noise = () => rng.stdUniform();
      noiseScale = 0.62;
    }
    const series = [rounded(rng.stdLaplace() * 0.9)];
    for (let t = 1; t < nStates; t++) {
      series.push(rounded(f(series[t - 1]) + noiseScale * noise()));
    }
    columns.push(series);
    laneInfo.push({
      name: header[j],
      mechanism: mechanisms[j].id,
      noise: ["Laplace", "centered exponential", "uniform"][j % 3],
      noiseScale,
    });
  }

  const rows = [];
  for (let t = 0; t < nStates; t++) {
    rows.push(roundRow(columns.map((series) => series[t])));
  }

  return {
    id: "T2",
    header,
    rows,
    nStates,
    laneInfo,
  };
}

function generateT3() {
  const rng = new DRBG(MASTER_SEED, "T3|linear-nongaussian");
  const internal = ["X1", "X2", "X3", "X4", "X5", "X6", "X7"];
  const columnOrder = rng.shuffle([0, 1, 2, 3, 4, 5, 6]);
  const rows = [];

  for (let i = 0; i < 960; i++) {
    const X1 = 1.05 * rng.stdLaplace();
    const X2 = 1.0 * rng.stdCenteredExp();
    const X3 =
      1.15 * X1 - 0.85 * X2 + 0.65 * rng.stdUniform();
    const X4 = 0.9 * X1 + 0.75 * rng.stdCenteredExp();
    const X5 =
      0.72 * X3 + 0.58 * X4 + 0.72 * rng.stdLaplace();
    const X6 =
      -0.68 * X2 + 0.82 * X5 + 0.68 * rng.stdLaplace();
    const X7 = 0.92 * X6 + 0.55 * rng.stdCenteredExp();
    const value = [X1, X2, X3, X4, X5, X6, X7];
    rows.push(roundRow(columnOrder.map((index) => value[index])));
  }

  const shuffledRows = rng.shuffle(rows);
  return {
    id: "T3",
    header: null,
    rows: shuffledRows,
    columnOrder,
    positionOf: Object.fromEntries(
      internal.map((node, index) => [node, columnOrder.indexOf(index) + 1]),
    ),
    edges: [
      ["X1", "X3"],
      ["X2", "X3"],
      ["X1", "X4"],
      ["X3", "X5"],
      ["X4", "X5"],
      ["X2", "X6"],
      ["X5", "X6"],
      ["X6", "X7"],
    ],
  };
}

function generateT4() {
  const rng = new DRBG(MASTER_SEED, "T4|periodic-spatiotemporal-field");
  const nRows = 480;
  const width = 12;
  const rows = [];
  rows.push(
    roundRow(
      Array.from({ length: width }, () => 0.75 * rng.stdLaplace()),
    ),
  );

  for (let t = 1; t < nRows; t++) {
    const previous = rows[t - 1];
    const current = [];
    for (let c = 0; c < width; c++) {
      const left = previous[(c - 1 + width) % width];
      const middle = previous[c];
      const right = previous[(c + 1) % width];
      const next =
        0.68 * Math.tanh(1.1 * middle) +
        0.52 * Math.sin(0.9 * left) -
        0.44 * Math.tanh(0.9 * right) +
        (0.18 * middle * right) /
          (1 + 0.12 * (middle * middle + right * right)) +
        0.28 * rng.stdCenteredExp();
      current.push(rounded(next));
    }
    rows.push(current);
  }

  return {
    id: "T4",
    header: null,
    rows,
    nRows,
    width,
  };
}

const datasets = [
  generateT1(),
  generateT2(),
  generateT3(),
  generateT4(),
];

for (const dataset of datasets) {
  dataset.dataRows = dataset.rows.length;
  dataset.columns = dataset.rows[0].length;
  dataset.fingerprint = fingerprint(dataset.header, dataset.rows);
  dataset.summary = summarize(dataset.rows);
}

const workbook = Workbook.create();

for (const dataset of datasets) {
  const sheet = workbook.worksheets.add(dataset.id);
  const matrix = dataset.header
    ? [dataset.header, ...dataset.rows]
    : dataset.rows;
  const totalRows = matrix.length;
  const totalColumns = matrix[0].length;
  const used = sheet.getRangeByIndexes(0, 0, totalRows, totalColumns);
  used.values = matrix;
  used.format.font = { name: "Aptos", size: 10, color: "#17212B" };
  used.format.verticalAlignment = "center";
  sheet.showGridLines = false;

  const firstDataRow = dataset.header ? 1 : 0;
  const dataRange = sheet.getRangeByIndexes(
    firstDataRow,
    0,
    totalRows - firstDataRow,
    totalColumns,
  );
  dataRange.format.numberFormat = "0.00000000";
  dataRange.format.horizontalAlignment = "right";
  dataRange.format.columnWidth = 15;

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
    range: "A1:F12",
    scale: 1,
    format: "png",
  });
  await fs.writeFile(
    path.join(PREVIEW_DIR, `${dataset.id}.png`),
    new Uint8Array(await preview.arrayBuffer()),
  );
}

const errorScan = await workbook.inspect({
  kind: "match",
  searchTerm:
    "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options: { useRegex: true, maxResults: 100 },
  summary: "final formula error scan",
});

const xlsx = await SpreadsheetFile.exportXlsx(workbook);
const outputPath = path.join(OUT_DIR, "causal_discovery_blind.xlsx");
await xlsx.save(outputPath);

const metadata = {
  created: CREATED,
  masterSeed: MASTER_SEED,
  output: outputPath,
  digits: DIGITS,
  datasets: datasets.map((dataset) => ({
    id: dataset.id,
    rows: dataset.dataRows,
    columns: dataset.columns,
    hasHeader: Boolean(dataset.header),
    header: dataset.header,
    fingerprint: dataset.fingerprint,
    summary: dataset.summary,
    ...(dataset.nameFor ? { nameFor: dataset.nameFor } : {}),
    ...(dataset.columnOrder ? { columnOrder: dataset.columnOrder } : {}),
    ...(dataset.edges ? { edges: dataset.edges } : {}),
    ...(dataset.positionOf ? { positionOf: dataset.positionOf } : {}),
    ...(dataset.nStates ? { nStates: dataset.nStates } : {}),
    ...(dataset.laneInfo ? { laneInfo: dataset.laneInfo } : {}),
    ...(dataset.nRows ? { nRows: dataset.nRows, width: dataset.width } : {}),
  })),
  errorScan: errorScan.ndjson,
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
      sheets: datasets.map((dataset) => ({
        id: dataset.id,
        dataRows: dataset.dataRows,
        columns: dataset.columns,
        header: dataset.header,
        fingerprint: dataset.fingerprint,
      })),
    },
    null,
    2,
  ),
);
