// Tests for arcade-publish's upload path. Self-contained: a local mock server
// plays line7-site (login, the Blob token route, the legacy upload route, the
// seeds routes) and the Vercel Blob API. No network, no live arcade.
//
// Run: node --test plugins/arcade/assets/arcade-publish.test.js
//
// The CLI reads its config from $HOME/.config/line7/arcade.json, so each run
// gets a throwaway HOME. ARCADE_PUBLISH_BLOB_API_URL (test-only) points the
// Blob upload at the mock.

const test = require("node:test");
const assert = require("node:assert/strict");
const http = require("node:http");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawn } = require("node:child_process");

const CLI = path.join(__dirname, "arcade-publish");
const MB = 1024 * 1024;
const CLIENT_TOKEN = "vercel_blob_client_storeABC_dGVzdC10b2tlbg";
const COOKIE = "line7_admin_session=test-session";

function startMock(opts = {}) {
  const calls = [];
  const seeds = [{ id: "seed-1", slug: "existing", name: "Existing", url: "https://old.example/old.html", featured: false, order: 1 }];
  const server = http.createServer((req, res) => {
    const chunks = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
      const body = Buffer.concat(chunks);
      const u = new URL(req.url, "http://x");
      calls.push({ method: req.method, path: u.pathname, search: u.search, headers: req.headers, body });
      const json = (status, obj, extra = {}) => {
        res.writeHead(status, { "content-type": "application/json", ...extra });
        res.end(JSON.stringify(obj));
      };
      if (req.method === "POST" && u.pathname === "/api/admin/session") {
        return json(200, { ok: true }, { "set-cookie": `${COOKIE}; Path=/; HttpOnly` });
      }
      if (req.method === "POST" && u.pathname === "/api/admin/upload/blob") {
        const status = opts.tokenStatus || 200;
        if (status === 404) return json(404, { error: "Not Found" });
        if (status !== 200) return json(status, { error: "Unauthorized" });
        return json(200, { type: "blob.generate-client-token", clientToken: CLIENT_TOKEN });
      }
      if (req.method === "PUT" && u.pathname === "/blobapi/") {
        const pathname = u.searchParams.get("pathname");
        const url = `https://store.public.blob.example/${pathname}`;
        return json(200, { url, downloadUrl: url + "?download=1", pathname, contentType: "text/html", contentDisposition: "inline", etag: "\"e\"" });
      }
      if (req.method === "POST" && u.pathname === "/api/admin/upload") {
        if (opts.tokenStatus !== 404) return json(500, { error: "legacy route should not be called" });
        return json(200, { id: "1700000000000", url: "https://store.public.blob.example/uploads/1700000000000.html" });
      }
      if (req.method === "DELETE" && u.pathname === "/api/admin/upload") return json(200, { ok: true });
      if (req.method === "GET" && u.pathname === "/api/admin/seeds") return json(200, { seeds });
      if (req.method === "POST" && u.pathname === "/api/admin/seeds") {
        if (opts.seedStatus) return json(opts.seedStatus, { error: "slug taken" });
        const p = JSON.parse(body.toString());
        return json(200, { seed: { id: "seed-new", ...p } });
      }
      if (req.method === "PATCH" && u.pathname === "/api/admin/seeds/seed-1") {
        const p = JSON.parse(body.toString());
        return json(200, { seed: { ...seeds[0], ...p }, previousUrl: seeds[0].url });
      }
      json(404, { error: "no mock for " + req.method + " " + u.pathname });
    });
  });
  return new Promise((resolve) => {
    server.listen(0, "127.0.0.1", () => resolve({ server, calls, port: server.address().port }));
  });
}

function makeHome(port) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "arcade-publish-test-"));
  fs.mkdirSync(path.join(home, ".config", "line7"), { recursive: true });
  fs.writeFileSync(
    path.join(home, ".config", "line7", "arcade.json"),
    JSON.stringify({ password: "pw", base: `http://127.0.0.1:${port}` })
  );
  return home;
}

function makePage(home, bytes, name = "page.html") {
  const file = path.join(home, name);
  const head = "<!doctype html><title>t</title>";
  fs.writeFileSync(file, head + "x".repeat(bytes - head.length));
  return file;
}

function run(args, home, port) {
  return new Promise((resolve) => {
    const child = spawn(process.execPath, [CLI, ...args], {
      env: { ...process.env, HOME: home, ARCADE_PUBLISH_BLOB_API_URL: `http://127.0.0.1:${port}/blobapi` },
      stdio: ["ignore", "pipe", "pipe"],
    });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => (stdout += d));
    child.stderr.on("data", (d) => (stderr += d));
    child.on("close", (code) => resolve({ code, stdout, stderr }));
  });
}

const find = (calls, method, p) => calls.filter((c) => c.method === method && c.path === p);

async function withMock(opts, fn) {
  const mock = await startMock(opts);
  const home = makeHome(mock.port);
  try {
    await fn(mock, home);
  } finally {
    mock.server.close();
    fs.rmSync(home, { recursive: true, force: true });
  }
}

test("a 6 MB page goes token -> Blob PUT -> seed with the library's headers and payloads", () =>
  withMock({}, async (mock, home) => {
    const file = makePage(home, 6 * MB);
    const r = await run(["publish", file, "--name", "Big Page"], home, mock.port);
    assert.equal(r.code, 0, r.stderr);
    assert.match(r.stdout, /Live: .*\/arcade\/big-page/);

    const order = mock.calls.map((c) => `${c.method} ${c.path}`);
    assert.deepEqual(order, [
      "POST /api/admin/session",
      "POST /api/admin/upload/blob",
      "PUT /blobapi/",
      "POST /api/admin/seeds",
    ]);

    const [tok] = find(mock.calls, "POST", "/api/admin/upload/blob");
    assert.equal(tok.headers.cookie, COOKIE);
    assert.equal(tok.headers["content-type"], "application/json");
    const event = JSON.parse(tok.body.toString());
    assert.equal(event.type, "blob.generate-client-token");
    assert.match(event.payload.pathname, /^uploads\/\d{13}\.html$/);
    assert.deepEqual(event.payload, { pathname: event.payload.pathname, clientPayload: null, multipart: false });
    const id = event.payload.pathname.slice("uploads/".length, -".html".length);

    const [put] = find(mock.calls, "PUT", "/blobapi/");
    assert.equal(put.search, "?" + new URLSearchParams({ pathname: event.payload.pathname }).toString());
    assert.equal(put.headers.authorization, `Bearer ${CLIENT_TOKEN}`);
    assert.equal(put.headers["x-api-version"], "12");
    assert.equal(put.headers["x-vercel-blob-access"], "public");
    assert.equal(put.headers["x-content-type"], "text/html");
    assert.equal(put.headers["x-api-blob-request-attempt"], "0");
    assert.match(put.headers["x-api-blob-request-id"], /^storeABC:\d+:[0-9a-f]+$/);
    assert.equal(put.headers.cookie, undefined, "the admin cookie must not go to Blob");
    assert.equal(put.body.length, 6 * MB);
    assert.deepEqual(put.body, fs.readFileSync(file));

    const [seed] = find(mock.calls, "POST", "/api/admin/seeds");
    assert.equal(seed.headers.cookie, COOKIE);
    assert.deepEqual(JSON.parse(seed.body.toString()), {
      name: "Big Page",
      url: `https://store.public.blob.example/uploads/${id}.html`,
      slug: "big-page",
      featured: false,
    });
    assert.equal(find(mock.calls, "POST", "/api/admin/upload").length, 0);
  }));

test("update of a 6 MB page uploads to Blob and PATCHes the seed url", () =>
  withMock({}, async (mock, home) => {
    const file = makePage(home, 6 * MB);
    const r = await run(["update", "existing", file], home, mock.port);
    assert.equal(r.code, 0, r.stderr);
    const [put] = find(mock.calls, "PUT", "/blobapi/");
    const pathname = new URLSearchParams(put.search).get("pathname");
    const [patch] = find(mock.calls, "PATCH", "/api/admin/seeds/seed-1");
    assert.deepEqual(JSON.parse(patch.body.toString()), { url: `https://store.public.blob.example/${pathname}` });
    // The old file named by previousUrl is cleaned up, as before.
    const dels = find(mock.calls, "DELETE", "/api/admin/upload").map((c) => JSON.parse(c.body.toString()).url);
    assert.deepEqual(dels, ["https://old.example/old.html"]);
  }));

test("a failed seed registration after a Blob upload removes the uploaded file", () =>
  withMock({ seedStatus: 409 }, async (mock, home) => {
    const file = makePage(home, 6 * MB);
    const r = await run(["publish", file, "--name", "Taken"], home, mock.port);
    assert.equal(r.code, 1);
    assert.match(r.stderr, /already taken.*the uploaded file was removed/);
    const [put] = find(mock.calls, "PUT", "/blobapi/");
    const pathname = new URLSearchParams(put.search).get("pathname");
    const dels = find(mock.calls, "DELETE", "/api/admin/upload").map((c) => JSON.parse(c.body.toString()).url);
    assert.deepEqual(dels, [`https://store.public.blob.example/${pathname}`]);
  }));

test("a small page falls back to the legacy FormData upload when the token route is 404", () =>
  withMock({ tokenStatus: 404 }, async (mock, home) => {
    const file = makePage(home, 1 * MB);
    const r = await run(["publish", file, "--name", "Small"], home, mock.port);
    assert.equal(r.code, 0, r.stderr);
    const order = mock.calls.map((c) => `${c.method} ${c.path}`);
    assert.deepEqual(order, [
      "POST /api/admin/session",
      "POST /api/admin/upload/blob",
      "POST /api/admin/upload",
      "POST /api/admin/seeds",
    ]);
    const [legacy] = find(mock.calls, "POST", "/api/admin/upload");
    assert.match(legacy.headers["content-type"], /^multipart\/form-data/);
    assert.ok(legacy.body.includes(Buffer.from('filename="page.html"')));
    const [seed] = find(mock.calls, "POST", "/api/admin/seeds");
    assert.equal(JSON.parse(seed.body.toString()).url, "https://store.public.blob.example/uploads/1700000000000.html");
  }));

test("a page over 4.4 MB fails clearly when the token route is 404", () =>
  withMock({ tokenStatus: 404 }, async (mock, home) => {
    const file = makePage(home, 5 * MB);
    const r = await run(["publish", file, "--name", "Too Big For Legacy"], home, mock.port);
    assert.equal(r.code, 1);
    assert.match(r.stderr, /\/api\/admin\/upload\/blob answered 404/);
    assert.match(r.stderr, /4\.4 MB/);
    assert.match(r.stderr, /Deploy the line7-site update/);
    assert.equal(find(mock.calls, "POST", "/api/admin/upload").length, 0);
    assert.equal(find(mock.calls, "POST", "/api/admin/seeds").length, 0);
  }));

test("a 401 from the token route fails clearly and uploads nothing", () =>
  withMock({ tokenStatus: 401 }, async (mock, home) => {
    const file = makePage(home, 6 * MB);
    const r = await run(["publish", file, "--name", "Nope"], home, mock.port);
    assert.equal(r.code, 1);
    assert.match(r.stderr, /refused an upload token \(401\)/);
    assert.match(r.stderr, /check the password/);
    assert.equal(find(mock.calls, "PUT", "/blobapi/").length, 0);
    assert.equal(find(mock.calls, "POST", "/api/admin/upload").length, 0);
    assert.equal(find(mock.calls, "POST", "/api/admin/seeds").length, 0);
  }));

test("an 11 MB page is refused before any request", () =>
  withMock({}, async (mock, home) => {
    const file = makePage(home, 11 * MB);
    const r = await run(["publish", file, "--name", "Huge"], home, mock.port);
    assert.equal(r.code, 1);
    assert.match(r.stderr, /the arcade limit is 10 MB/);
    assert.equal(mock.calls.length, 0);
  }));
