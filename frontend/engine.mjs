const BENIGN = new Set(['benign', 'normal', '0', 'background', 'unknown benign']);
const ALIASES = {
  timestamp: ['timestamp', 'flow start', 'flow start time', 'datetime', 'date time', 'time', 'start time'],
  src: ['source ip', 'src ip', 'srcip', 'source address', 'source', 'src address', 'source identifier'],
  dst: ['destination ip', 'dst ip', 'dstip', 'destination address', 'destination', 'dst address', 'destination identifier'],
  sport: ['source port', 'src port', 'sport'],
  dport: ['destination port', 'dst port', 'dport'],
  protocol: ['protocol', 'proto'],
  label: ['label', 'class', 'attack', 'attack type', 'event type'],
  bytes: ['total length of fwd packets', 'total length of bwd packets', 'flow bytes', 'bytes', 'total bytes', 'totlen fwd pkts'],
  packets: ['total fwd packets', 'total packets', 'packets', 'packet count', 'tot fwd pkts'],
  duration: ['flow duration', 'duration', 'flow duration us']
};
const normHeader = value => String(value ?? '').replace(/^\uFEFF/, '').trim().toLowerCase().replace(/[_-]+/g, ' ').replace(/\s+/g, ' ');

export function parseCSV(text) {
  if (typeof text !== 'string' || !text.trim()) throw new Error('The CSV is empty. Choose a file that contains a header row and records.');
  const matrix = [];
  let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i += 1) {
    const c = text[i];
    if (c === '"' && quoted && text[i + 1] === '"') { cell += '"'; i += 1; }
    else if (c === '"') quoted = !quoted;
    else if (!quoted && c === ',') { row.push(cell); cell = ''; }
    else if (!quoted && (c === '\n' || c === '\r')) {
      if (c === '\r' && text[i + 1] === '\n') i += 1;
      row.push(cell); if (row.some(v => v.trim() !== '')) matrix.push(row);
      row = []; cell = '';
    } else cell += c;
  }
  if (quoted) throw new Error('A quoted field is not closed. Check the CSV formatting and try again.');
  row.push(cell); if (row.some(v => v.trim() !== '')) matrix.push(row);
  if (matrix.length < 2) throw new Error('This CSV has a header but no data records.');
  const headers = matrix[0].map(normHeader);
  const findColumn = key => {
    for (const alias of ALIASES[key]) { const i = headers.indexOf(normHeader(alias)); if (i >= 0) return i; }
    if (key === 'bytes') return headers.findIndex(h => h.includes('bytes') || h.includes('length of fwd'));
    if (key === 'packets') return headers.findIndex(h => h.includes('packets') || h.includes('pkt'));
    return -1;
  };
  const index = Object.fromEntries(Object.keys(ALIASES).map(key => [key, findColumn(key)]));
  const missing = ['timestamp', 'src', 'dst'].filter(key => index[key] < 0);
  if (missing.length) throw new Error(`Missing required columns: ${missing.map(k => ({timestamp:'timestamp',src:'source IP',dst:'destination IP'}[k])).join(', ')}. Include a time field and source/destination identifiers.`);
  const alerts = [], errors = [];
  for (let r = 1; r < matrix.length; r += 1) {
    const cells = matrix[r];
    if (cells.length !== headers.length) { errors.push({ row: r + 1, reason: `Expected ${headers.length} columns; found ${cells.length}.` }); continue; }
    const raw = Object.fromEntries(headers.map((h, j) => [h, cells[j]]));
    const timestamp = parseTimestamp(cells[index.timestamp]);
    const src = clean(cells[index.src]), dst = clean(cells[index.dst]);
    if (!timestamp || !src || !dst) { errors.push({ row: r + 1, reason: !timestamp ? 'Timestamp is missing or invalid.' : 'Source or destination identifier is missing.' }); continue; }
    const num = key => index[key] >= 0 ? finiteNumber(cells[index[key]]) : 0;
    const label = index.label >= 0 ? clean(cells[index.label]) : '';
    alerts.push({
      id: `ALT-${String(r).padStart(5, '0')}`, timestamp: timestamp.toISOString(), src, dst,
      sport: index.sport >= 0 ? clean(cells[index.sport]) : '', dport: index.dport >= 0 ? clean(cells[index.dport]) : '',
      protocol: index.protocol >= 0 ? (clean(cells[index.protocol]) || 'Unknown') : 'Unknown',
      label: label || 'Unlabeled', bytes: Math.max(0, num('bytes')), packets: Math.max(0, num('packets')),
      duration: Math.max(0, num('duration')), raw
    });
  }
  const seen = new Set(), unique = [];
  for (const alert of alerts) {
    const key = JSON.stringify(alert.raw);
    if (seen.has(key)) { errors.push({ row: Number(alert.id.slice(4)), reason: 'Exact duplicate record removed.' }); continue; }
    seen.add(key); unique.push(alert);
  }
  if (!unique.length) throw new Error(`No usable records were found. ${errors.length} row(s) were skipped.`);
  return { alerts: unique, errors, inputRows: matrix.length - 1, removedDuplicates: alerts.length - unique.length };
}

function parseTimestamp(value) {
  const s = clean(value);
  if (!s) return null;
  const dmy = s.match(/^(\d{1,2})[/-](\d{1,2})[/-](\d{4})(?:\s+(\d{1,2}):(\d{2}):(\d{2})(?:\.(\d+))?)?$/);
  let d;
  if (dmy) {
    const [, day, month, year, hour = '0', minute = '0', second = '0'] = dmy;
    d = new Date(Number(year), Number(month) - 1, Number(day), Number(hour), Number(minute), Number(second));
    if (d.getFullYear() !== Number(year) || d.getMonth() !== Number(month) - 1 || d.getDate() !== Number(day) || Number(hour) > 23 || Number(minute) > 59 || Number(second) > 59) return null;
  }
  else d = new Date(s);
  return Number.isNaN(d.getTime()) ? null : d;
}
const clean = v => String(v ?? '').trim();
const finiteNumber = v => { const n = Number(String(v ?? '').replace(/,/g, '')); return Number.isFinite(n) ? n : 0; };
const isSuspicious = alert => !BENIGN.has(clean(alert.label).toLowerCase()) && clean(alert.label).toLowerCase() !== 'unlabeled';
const suspicionFromFeatures = alert => alert.packets >= 2500 || alert.bytes >= 1500000;

function contextWeight(events) {
  const text = events.map(e => e.label.toLowerCase()).join(' ');
  if (/ddos|dos|hulk|goldeneye|slowloris|slowhttptest/.test(text)) return 28;
  if (/bot|infiltration|heartbleed/.test(text)) return 25;
  if (/brute|patator|ftp|ssh/.test(text)) return 23;
  if (/port.?scan|scan|web.?attack|xss|sql.?injection/.test(text)) return 20;
  return events.some(e => isSuspicious(e)) ? 16 : 10;
}
function labelTitle(events) {
  const label = events.find(e => isSuspicious(e))?.label;
  if (!label) return 'Unusual high-volume network activity';
  return label.replace(/[_-]+/g, ' ').replace(/\s+/g, ' ').trim().replace(/\b\w/g, c => c.toUpperCase());
}
const severityFor = score => score >= 80 ? 'Critical' : score >= 60 ? 'High' : score >= 30 ? 'Medium' : 'Low';
const sortEvents = events => [...events].sort((a, b) => Date.parse(a.timestamp) - Date.parse(b.timestamp));

export function analyzeRecords(alerts, windowMinutes = 15) {
  const candidates = alerts.filter(a => isSuspicious(a) || suspicionFromFeatures(a));
  const buckets = new Map();
  for (const alert of sortEvents(candidates)) {
    const key = alert.src && alert.src !== 'Unknown' ? `src:${alert.src}` : `pair:${alert.src}|${alert.dst}`;
    const list = buckets.get(key) || []; list.push(alert); buckets.set(key, list);
  }
  const groups = [];
  for (const [key, events] of buckets) {
    let current = [];
    for (const event of events) {
      if (current.length && (Date.parse(event.timestamp) - Date.parse(current[current.length - 1].timestamp)) > windowMinutes * 60000) {
        groups.push({ key, events: current }); current = [];
      }
      current.push(event);
    }
    if (current.length) groups.push({ key, events: current });
  }
  return groups.map(({key, events}) => {
    const ordered = sortEvents(events);
    const sharedSource = ordered[0].src;
    const labelCount = new Set(ordered.filter(isSuspicious).map(e => e.label)).size;
    const spanMinutes = Math.max(0, (Date.parse(ordered.at(-1).timestamp) - Date.parse(ordered[0].timestamp)) / 60000);
    const repeated = ordered.length > 1;
    const base = 8;
    const eventPoints = Math.min(ordered.length * 6, 28);
    const labelPoints = labelCount > 1 ? 8 : 0;
    const temporalPoints = spanMinutes <= 5 ? 6 : 0;
    const volumePoints = ordered.some(e => e.packets >= 2500 || e.bytes >= 1500000) ? 10 : 0;
    const repeatPoints = repeated ? 12 : 0;
    const score = Math.min(100, Math.max(0, Math.round(base + eventPoints + contextWeight(ordered) + repeatPoints + labelPoints + temporalPoints + volumePoints)));
    const severity = severityFor(score);
    const ids = ordered.map(e => e.id);
    const id = `INC-${hash(`${key}|${ids.join(',')}`)}`;
    const firstSeen = ordered[0].timestamp, lastSeen = ordered.at(-1).timestamp;
    const evidence = [];
    if (repeated) evidence.push(`${ordered.length} related records share source ${sharedSource}.`);
    if (spanMinutes <= windowMinutes && repeated) evidence.push(`Events occurred within ${spanMinutes.toFixed(1)} minutes (correlation window: ${windowMinutes} minutes).`);
    const labels = [...new Set(ordered.filter(isSuspicious).map(e => e.label))];
    if (labels.length) evidence.push(`Dataset label${labels.length > 1 ? 's' : ''} observed: ${labels.join(', ')}. Label is source data, not independent validation.`);
    if (ordered.some(e => e.bytes || e.packets)) evidence.push(`Observed flow-volume fields on ${ordered.filter(e => e.bytes || e.packets).length} of ${ordered.length} associated record(s).`);
    const factors = [
      { name: 'Baseline priority', points: base, detail: 'Starting score before record-specific factors' },
      { name: 'Event volume', points: eventPoints, detail: `${ordered.length} associated record(s)` },
      { name: 'Observed label context', points: contextWeight(ordered), detail: labels.length ? labels.join(', ') : 'High-volume heuristic only' },
      { name: 'Repeated source activity', points: repeatPoints, detail: repeated ? `Shared source ${sharedSource}` : 'Single record' },
      { name: 'Multiple label types', points: labelPoints, detail: `${labelCount} distinct non-benign label type(s)` },
      { name: 'Temporal clustering', points: temporalPoints, detail: `${spanMinutes.toFixed(1)} minute span` },
      { name: 'Flow volume', points: volumePoints, detail: 'Large packet/byte count when present' }
    ];
    return { id, title: labelTitle(ordered), firstSeen, lastSeen, riskScore: score, severity, eventCount: ordered.length, source: sharedSource, destination: ordered.at(-1).dst, evidence, factors, events: ordered, correlationKey: key };
  }).sort((a, b) => b.riskScore - a.riskScore || Date.parse(b.firstSeen) - Date.parse(a.firstSeen));
}
function hash(text) { let h = 2166136261; for (let i = 0; i < text.length; i += 1) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16).toUpperCase().padStart(8, '0'); }

export function getDemoAlerts() {
  const base = Date.parse('2026-12-26T10:00:00Z');
  const rows = [
    ['198.51.100.24','203.0.113.12','TCP','DDoS',3400,2400000,0],
    ['198.51.100.24','203.0.113.12','TCP','DDoS',4100,3100000,90],
    ['198.51.100.24','203.0.113.16','TCP','DDoS',3800,2800000,210],
    ['192.0.2.44','203.0.113.8','TCP','PortScan',26,14000,480],
    ['192.0.2.44','203.0.113.9','TCP','PortScan',32,18000,540],
    ['192.0.2.44','203.0.113.10','TCP','PortScan',29,16000,600],
    ['203.0.113.73','192.0.2.88','TCP','SSH-Bruteforce',530,420000,900],
    ['203.0.113.73','192.0.2.88','TCP','SSH-Bruteforce',610,510000,1020],
    ['203.0.113.73','192.0.2.88','TCP','SSH-Bruteforce',580,480000,1110],
    ['192.0.2.19','203.0.113.44','UDP','Benign',120,80000,1440],
    ['192.0.2.20','203.0.113.45','TCP','Benign',88,33000,1510],
    ['192.0.2.21','203.0.113.46','TCP','Benign',230,120000,1620],
    ['198.51.100.81','203.0.113.31','TCP','Web Attack',210,185000,2010],
    ['198.51.100.81','203.0.113.31','TCP','Web Attack',244,205000,2070],
    ['198.51.100.92','203.0.113.55','TCP','Bot',3020,2200000,2600],
    ['198.51.100.92','203.0.113.55','TCP','Bot',3500,2700000,2700],
    ['192.0.2.51','203.0.113.60','TCP','Benign',64,22000,3060],
    ['198.51.100.24','203.0.113.12','TCP','DDoS',3900,2900000,3120]
  ];
  return rows.map((r, i) => ({ id:`ALT-${String(i+1).padStart(5,'0')}`, src:r[0], dst:r[1], protocol:r[2], label:r[3], packets:r[4], bytes:r[5], timestamp:new Date(base + r[6] * 1000).toISOString(), sport:String(41000 + i), dport:r[3] === 'SSH-Bruteforce' ? '22' : '443', duration: r[6] % 70000, raw:{} }));
}
