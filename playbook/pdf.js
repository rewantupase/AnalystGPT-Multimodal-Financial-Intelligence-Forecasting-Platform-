// Usage: node pdf.js ai AI-Engineer-Playbook.pdf  (needs playwright)
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 760, height: 1000 }, colorScheme: 'light' });
  await p.goto('file://' + path.join(__dirname, process.argv[2], 'site/index.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => { document.body.classList.add('print'); document.querySelectorAll('.tool').forEach(t => { const h = t.previousElementSibling; if (h && h.tagName == 'H3') h.hidden = true; }); document.querySelectorAll('main>[hidden]').forEach(e => e.hidden = false); document.querySelectorAll('details').forEach(d => d.open = true); });
  await p.pdf({ path: path.join(__dirname, process.argv[2], process.argv[3]), width: '180mm', height: '250mm', printBackground: true, outline: true, tagged: true, margin: { top: '14mm', bottom: '16mm', left: '14mm', right: '14mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: '<div style="font:9px Arial;width:100%;text-align:center;color:#666"><span class="pageNumber"></span></div>' });
  await b.close();
})();
