import {test,expect} from '@playwright/test';
import {readFileSync} from 'node:fs';
const catalog=JSON.parse(readFileSync(new URL('../data/catalog.json',import.meta.url),'utf8')) as {count:number;entries:{category:string}[]};
const base='/open-tool-index/';
const markdown='# Repository readme\n\nRead **this**.';
const fixture={type:'file',encoding:'base64',size:Buffer.byteLength(markdown),content:Buffer.from(markdown).toString('base64'),path:'README.md',html_url:'https://github.com/ollama/ollama/blob/main/README.md'};

test('hash-aware CSP and no-referrer meta allow navigation, search, README fetch and submission helper',async({page})=>{
  await page.addInitScript(()=>{
    (window as unknown as {__cspViolations:unknown[]}).__cspViolations=[];
    document.addEventListener('securitypolicyviolation',event=>{
      (window as unknown as {__cspViolations:unknown[]}).__cspViolations.push({directive:event.violatedDirective,blocked:event.blockedURI});
    });
  });
  const cspConsole:string[]=[];
  const errors:string[]=[];
  page.on('console',message=>{if(/Content Security Policy/i.test(message.text()))cspConsole.push(message.text());});
  page.on('pageerror',error=>errors.push(error.message));
  await page.route('https://api.github.com/repos/**/readme',route=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(fixture)}));

  await page.goto(base);
  const meta=await page.evaluate(()=>{
    const head=[...document.head.children];
    const csp=document.querySelector('meta[http-equiv="Content-Security-Policy"]')?.getAttribute('content')??'';
    const referrers=[...document.querySelectorAll('meta[name="referrer"]')].map(el=>el.getAttribute('content'));
    return {
      csp,
      referrers,
      cspIndex:head.findIndex(el=>el.matches('meta[http-equiv="Content-Security-Policy"]')),
      firstScriptIndex:head.findIndex(el=>el.tagName==='SCRIPT'),
    };
  });
  expect(meta.csp).toContain("default-src 'self'");
  expect(meta.csp).toContain("object-src 'none'");
  expect(meta.csp).toContain("base-uri 'self'");
  expect(meta.csp).not.toContain("'unsafe-inline'");
  expect(meta.csp).not.toContain("'unsafe-eval'");
  expect(meta.referrers).toEqual(['no-referrer']);
  expect(meta.cspIndex).toBeGreaterThanOrEqual(0);
  expect(meta.cspIndex).toBeLessThan(meta.firstScriptIndex);

  // Exercise hydration and the same-origin catalog fetch.
  await page.getByLabel('Search every listing').fill('Ollama');
  await expect(page.getByText('1 matching tools')).toBeVisible();

  // Pagination on the search route.
  await page.goto(base+'search/');
  await expect(page.getByText(`Showing 1–${Math.min(10,catalog.count)} of ${catalog.count}`)).toBeVisible();
  await page.getByRole('button',{name:'Next →'}).click();
  await expect(page.getByText(`Showing 11–${Math.min(20,catalog.count)} of ${catalog.count}`)).toBeVisible();

  // Dynamic README request is permitted by connect-src and renders.
  await page.goto(base+'tool/ollama/');
  await expect(page.getByText('Repository readme',{exact:true})).toBeVisible();

  // External submission helper script loads under script-src 'self'.
  await page.goto(base+'contribute.html');
  await expect(page.locator('#submit-form')).toBeVisible();

  // Copied standalone policy page carries the same hardened head.
  await page.goto(base+'privacy.html');
  const policy=await page.evaluate(()=>({
    csp:document.querySelector('meta[http-equiv="Content-Security-Policy"]')?.getAttribute('content')??'',
    referrer:document.querySelector('meta[name="referrer"]')?.getAttribute('content'),
  }));
  expect(policy.csp).toContain("default-src 'self'");
  expect(policy.referrer).toBe('no-referrer');

  expect(cspConsole).toEqual([]);
  expect(errors).toEqual([]);
  expect(await page.evaluate(()=>(window as unknown as {__cspViolations:unknown[]}).__cspViolations)).toEqual([]);
});
