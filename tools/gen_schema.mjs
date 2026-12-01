/**
 * Turn the OpenAPI snapshot into the frontend's TypeScript types.
 *
 * The generated file is never hand-edited (DEV-HELP-04, DEV-HELP-05).
 * Run through `make export-contracts`.
 */

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const specPath = resolve(root, "contracts/backend/openapi.json");
const outputPath = resolve(root, "frontend/src/api/schema.d.ts");

/** A JSON-schema type as a TypeScript type. */
function toType(schema) {
  if (!schema) return "unknown";
  if (schema.$ref) return schema.$ref.split("/").pop();
  if (schema.anyOf) {
    const parts = schema.anyOf.map((entry) => toType(entry));
    return [...new Set(parts)].join(" | ");
  }
  if (schema.enum) return schema.enum.map((value) => `'${value}'`).join(" | ");
  if (schema.type === "array") return `${toType(schema.items)}[]`;
  if (schema.type === "string") return "string";
  if (schema.type === "integer" || schema.type === "number") return "number";
  if (schema.type === "boolean") return "boolean";
  if (schema.type === "null") return "null";
  if (schema.type === "object" && schema.additionalProperties) {
    return "Record<string, unknown>";
  }
  return "unknown";
}

/** One interface per schema in the spec. */
function renderSchemas(schemas) {
  return Object.entries(schemas ?? {})
    .map(([name, schema]) => {
      const required = new Set(schema.required ?? []);
      const fields = Object.entries(schema.properties ?? {})
        .map(([field, definition]) => {
          const optional = required.has(field) ? "" : "?";
          return `  ${field}${optional}: ${toType(definition)};`;
        })
        .join("\n");
      return `export interface ${name} {\n${fields}\n}`;
    })
    .join("\n\n");
}

function main() {
  const spec = JSON.parse(readFileSync(specPath, "utf8"));
  const header = [
    "// Generated from contracts/backend/openapi.json by tools/gen_schema.mjs.",
    "// Never hand-edit this file (DEV-HELP-04).",
    "",
  ].join("\n");
  mkdirSync(dirname(outputPath), { recursive: true });
  writeFileSync(outputPath, `${header}\n${renderSchemas(spec.components?.schemas)}\n`);
  console.log("wrote frontend/src/api/schema.d.ts");
}

main();
