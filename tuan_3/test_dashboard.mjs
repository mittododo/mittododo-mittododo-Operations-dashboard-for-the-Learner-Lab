import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const html = readFileSync(new URL('../tuan_2/index.html', import.meta.url), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

class Element {
  children = [];
  textContent = '';
  attributes = {};
  addEventListener(name, listener) { this[name] = listener; }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  createTHead() { return this.addElement('thead'); }
  createTBody() { return this.addElement('tbody'); }
  insertRow() { return this.addElement('tr'); }
  addElement(name) {
    const child = new Element(name);
    this.append(child);
    return child;
  }
  constructor(name) { this.name = name; }
  text() { return [this.textContent, ...this.children.map(child => child.text())].filter(Boolean).join(' '); }
}

function setup(reply) {
  const ids = Object.fromEntries(['query', 'start', 'end', 'status', 'token', 'inventory', 'machines', 'cost']
    .map(id => [id, new Element(id)]));
  const requests = [];
  const button = new Element('button');
  ids.token.value = 'local-fixture';
  runInNewContext(script, {
    document: { getElementById: id => ids[id], createElement: name => new Element(name) },
    URLSearchParams,
    fetch: async (url, options) => {
      requests.push({ url, options });
      return reply;
    },
  });
  return {
    ids, requests, button,
    refresh: () => ids.query.submit({ preventDefault() {}, submitter: button }),
  };
}

test('dashboard renders fresh, stale, empty and missing snapshots distinctly', async () => {
  const state = setup({
    ok: true,
    json: async () => ({
      inventory: {
        EC2: { status: 'OK', data: { running: 2 }, observedAt: '2026-01-01T01:00:00Z' },
        RDS: { status: 'STALE', data: { available: 3 }, observedAt: '2026-01-01T00:00:00Z' },
        EKS: { status: 'EMPTY', data: { active: 0 }, observedAt: '2026-01-01T01:00:00Z' },
        SAGEMAKER: { status: 'NO_DATA' },
      },
      cost: {
        '2026-01': { status: 'OK', days: [{ day: '2026-01-01', amount: '1.00', unit: 'USD', estimated: true }] },
      },
    }),
  });
  await state.refresh();
  const [fresh, stale, empty, missing] = state.ids.inventory.children;
  assert.match(fresh.text(), /EC2 Đã cập nhật running · 2 Cập nhật UTC/);
  assert.match(stale.text(), /RDS Dữ liệu cũ available · 3 Cập nhật UTC · 2026-01-01T00/);
  assert.match(empty.text(), /EKS Không có tài nguyên active · 0/);
  assert.equal(missing.text().trim(), 'SAGEMAKER Chưa có snapshot');
  assert.match(state.ids.cost.text(), /2026-01-01 1.00 USD Ước tính/);
  assert.equal(state.ids.status.textContent, 'Đã tải dữ liệu.');
  assert.equal(state.button.disabled, false);
  assert.equal(state.requests[0].options.headers.Authorization, 'Bearer local-fixture');
});

test('running EC2, monthly total independent of date filter, stale and cleared views', async () => {
  const vm = {id:'i-demo', name:'<lab>', type:'t3.micro'};
  const ec2 = {status:'STALE', data:{running:1}, instances:[vm], observedAt:'2026-12-26'};
  const month = {days:[], monthUsd:'10.2', thresholdUsd:'10', reached:true, status:'OK'};
  const reply = {ok:true, json:async()=>({region:'us-east-1', inventory:{EC2:ec2}, cost:{'2026-12':month}})};
  const page = setup(reply);
  await page.refresh();
  assert.match(page.ids.machines.text(), /Dữ liệu cũ.*<lab> i-demo t3.micro Running/);
  assert.match(page.ids.cost.text(), /10.2000 USD \/ 10 USD · Đã chạm ngưỡng/);
  ec2.data.running = 0;
  await page.refresh();
  assert.equal(page.ids.machines.text(), '');
  reply.ok = false;
  reply.status = 401;
  await page.refresh();
  assert.equal(page.ids.cost.text(), '');
});

for (const status of [401, 503]) {
  test('dashboard displays HTTP ' + status + ' and restores the refresh button', async () => {
    const state = setup({ ok: false, status });
    await state.refresh();
    assert.equal(state.ids.status.textContent, 'API phản hồi HTTP ' + status);
    assert.equal(state.ids.inventory.children.length, 0);
    assert.equal(state.button.disabled, false);
  });
}
