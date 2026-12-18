import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";

const here = path.dirname(fileURLToPath(import.meta.url));
const workbookPath = path.resolve(here, "..", "causal_discovery_blind.xlsx");
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(workbookPath));

for (const [sheetName, range] of [
  ["T3", "A1:G12"],
  ["T4", "A1:L12"],
]) {
  const preview = await workbook.render({
    sheetName,
    range,
    scale: 1,
    format: "png",
  });
  await fs.writeFile(
    path.join(here, "previews", `${sheetName}_full.png`),
    new Uint8Array(await preview.arrayBuffer()),
  );
}

console.log("FULL_WIDTH_RENDERS_OK");
