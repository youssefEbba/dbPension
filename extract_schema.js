const fs = require('fs');
const path = require('path');

const TABLES_DIR = path.join(__dirname, 'table');
const TABLES_TO_PROCESS = [
  "ETAT", "LOCALITE", "MINISTERE", "NATURE", "MOTIF_DEP_RETR", "SITUATION_MATRIMONIALE",
  "GRADE_MILITAIRE", "ETPAYEUR", "ELEMENT", "ELEMENTNAT", "GROUPE_ELEMENT", "PARAMETVAR",
  "PAYS", "PENSIONNE", "PENSPRINC", "PENSIONNE_PARENT", "CONJOINT", "ENFANT", "VEUVE",
  "ORPHELINS", "MANDATS", "ORDRERECET", "REPLEGAL", "PAIECONTROL", "PAIEMOIS",
  "PAIEMOIS_ELEMENT", "PAIEMOIS_NOTE", "MESSAGES", "TMPPENSIONNE", "TMPCONJOINT",
  "TMPMANDATS", "TMPORDRE", "REF_TRIMESTRE", "REF_SENS", "REF_MOIS", "PARAMETRE",
];

function extractColumns(html) {
  const columns = [];
  const start = html.indexOf('id="Master.0"');
  if (start === -1) return columns;
  const end = html.indexOf('id="Master.1"', start);
  const section = html.substring(start, end === -1 ? undefined : end);
  const trRegex = /<tr[^>]*>(.*?)<\/tr>/gs;
  let m;
  while ((m = trRegex.exec(section)) !== null) {
    const cellRegex = /<t[dh][^>]*>([^<]*)<\/t[dh]>/g;
    const cells = [];
    let cm;
    while ((cm = cellRegex.exec(m[1])) !== null) cells.push(cm[1].trim());
    if (cells.length >= 3 && cells[0] !== 'COLUMN_NAME') {
      const dataType = cells[1].replace(/\u00a0/g, ' ').replace(/&nbsp;/g, ' ');
      columns.push([cells[0], dataType, cells[2]]);
    }
  }
  return columns;
}

const results = {};
for (const tableName of TABLES_TO_PROCESS) {
  const filepath = path.join(TABLES_DIR, `${tableName}.html`);
  if (!fs.existsSync(filepath)) {
    results[tableName] = null;
    continue;
  }
  const html = fs.readFileSync(filepath, 'utf8');
  results[tableName] = extractColumns(html);
}

let out = "# Oracle table schemas - (column_name, data_type, nullable)\n# Use for CREATE TABLE DDL generation\n\n";
for (const tableName of TABLES_TO_PROCESS) {
  const cols = results[tableName];
  if (cols === null) {
    out += `# ${tableName}: FILE NOT FOUND\n`;
  } else {
    out += `TABLE: ${tableName}\n`;
    for (const c of cols) {
      out += `  (${c[0]}, ${c[1]}, ${c[2]})\n`;
    }
    out += '\n';
  }
}
fs.writeFileSync(path.join(__dirname, 'oracle_schema_extract.txt'), out);
console.log(out);
