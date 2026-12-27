import test from 'node:test';
import assert from 'node:assert/strict';
import { analyzeRecords, getDemoAlerts, parseCSV } from '../engine.mjs';

test('parses CIC-style CSV headers, quoted values, and normalizes records', () => {
  const csv = 'Timestamp, Source IP, Destination IP, Protocol, Label, Total Fwd Packets\n"26/12/2026 10:00:00",198.51.100.1,203.0.113.1,TCP,DDoS,3000\n';
  const result = parseCSV(csv);
  assert.equal(result.alerts.length, 1);
  assert.equal(result.alerts[0].src, '198.51.100.1');
  assert.equal(result.alerts[0].label, 'DDoS');
  assert.equal(result.alerts[0].packets, 3000);
  assert.equal(new Date(result.alerts[0].timestamp).getFullYear(), 2026);
});

test('rejects empty input and missing required columns with readable errors', () => {
  assert.throws(() => parseCSV('  '), /empty/i);
  assert.throws(() => parseCSV('Source IP,Destination IP\na,b'), /Missing required columns: timestamp/i);
});

test('skips malformed records but retains valid rows and distinct flows', () => {
  const csv = 'Timestamp,Source IP,Destination IP,Label,Packets\n2026-12-26T10:00:00Z,a,b,Scan,3\n2026-12-26T10:00:00Z,a,b,Scan,4\nnot-a-time,c,d,Scan,2\n2026-12-26T10:01:00Z,e,f,Scan,4,extra\n';
  const result = parseCSV(csv);
  assert.equal(result.alerts.length, 2);
  assert.equal(result.errors.length, 2);
  assert.equal(result.removedDuplicates, 0);
});

test('removes exact duplicates but rejects invalid day-month dates', () => {
  const csv = 'Timestamp,Source IP,Destination IP,Label\n26/12/2026 10:00:00,a,b,Scan\n26/12/2026 10:00:00,a,b,Scan\n31/02/2026 10:00:00,c,d,Scan\n';
  const result = parseCSV(csv);
  assert.equal(result.alerts.length, 1);
  assert.equal(result.removedDuplicates, 1);
  assert.equal(result.errors.length, 2);
});

test('groups related records deterministically, scores 0-100, and emits evidence', () => {
  const alerts = getDemoAlerts();
  const first = analyzeRecords(alerts), second = analyzeRecords(alerts);
  assert.deepEqual(first.map(i => i.id), second.map(i => i.id));
  assert.ok(first.length >= 4);
  for (const incident of first) {
    assert.ok(incident.riskScore >= 0 && incident.riskScore <= 100);
    assert.ok(['Low', 'Medium', 'High', 'Critical'].includes(incident.severity));
    assert.ok(incident.evidence.length > 0);
    assert.equal(incident.factors.reduce((sum, factor) => sum + factor.points, 0), incident.riskScore);
    assert.deepEqual(incident.events, [...incident.events].sort((a,b) => Date.parse(a.timestamp)-Date.parse(b.timestamp)));
  }
});

test('demo exercises the Medium, High, and Critical severity ranges', () => {
  const incidents = analyzeRecords(getDemoAlerts());
  assert.ok(incidents.some(i => i.severity === 'Critical'));
  assert.ok(incidents.some(i => i.severity === 'High'));
  assert.ok(incidents.some(i => i.severity === 'Medium'));
});
