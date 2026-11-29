// node render.js <view> <w> <h> <out.png> [extra query]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [view, w, h, out, extra] = process.argv.slice(2);
const root = __dirname;
const types = {'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const srv = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, {'Content-Type': types[path.extname(p)] || 'application/octet-stream'}); res.end(d); });
}).listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const pg = await b.newPage({viewport:{width:+w, height:+h}});
  pg.on('console', m => { if (m.type()==='error') console.log('console:', m.text()); });
  pg.on('pageerror', e => { console.log('pageerror:', e.message); process.exit(2); });
  const t0 = Date.now();
  await pg.goto(`http://localhost:${port}/index.html?view=${view}&w=${w}&h=${h}${extra?'&'+extra:''}`);
  await pg.waitForFunction(() => window.__done === true, null, {timeout: 900000});
  const data = await pg.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
  fs.writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
  console.log(view, 'rendered in', ((Date.now()-t0)/1000).toFixed(1), 's');
  await b.close(); srv.close();
});
