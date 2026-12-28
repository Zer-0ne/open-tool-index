import {test,expect} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
const base='/open-tool-index/';
const widths=[320,360,375,390,414,540,639,640,641,767,768,769,820,1023,1024,1025,1279,1280,1281,1440,1920,2560];
const routes=['','category/ai-agents/','search/','tool/ollama/','contribute.html','privacy.html'];
const fixture='# Repository readme\n\nA readable document with a long line of inline code.\n\n| Name | Value |\n|---|---|\n| Sample | 1 |';
test.beforeEach(async({page})=>{
 await page.route('https://api.github.com/repos/ollama/ollama/readme',route=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({type:'file',encoding:'base64',size:Buffer.byteLength(fixture),content:Buffer.from(fixture).toString('base64'),path:'README.md',html_url:'https://github.com/ollama/ollama/blob/main/README.md'})}));
 await page.emulateMedia({reducedMotion:'reduce'});
});
test('all six critical routes reflow across 22 viewport widths and breakpoints',async({page})=>{
 test.setTimeout(120000);
 for(const route of routes){
  await page.goto(base+route);
  if(route==='tool/ollama/')await expect(page.getByText('Repository readme',{exact:true})).toBeVisible();
  await expect(page.locator('h1')).toHaveCount(1);
  for(const width of widths){
   await page.setViewportSize({width,height:900});
   const dims=await page.evaluate(()=>({width:window.innerWidth,scroll:document.documentElement.scrollWidth,body:document.body.scrollWidth}));
   expect(dims.scroll,route+' at '+width+'px: '+JSON.stringify(dims)).toBeLessThanOrEqual(width+1);
   expect(dims.body,route+' body at '+width+'px').toBeLessThanOrEqual(width+1);
  }
 }
 console.log(`Checked ${routes.length*widths.length} route/viewport combinations (${widths.join(', ')} CSS px).`);
});
test('axe WCAG 2.x A/AA automated checks at desktop and mobile',async({page})=>{
 test.setTimeout(150000);
 const failures:{path:string;width:number;violations:{id:string;impact:string|null|undefined;nodes:string[]}[]}[]=[];
 for(const width of [390,1440]){
  await page.setViewportSize({width,height:900});
  for(const route of routes){
   await page.goto(base+route);
   if(route==='tool/ollama/')await expect(page.getByText('Repository readme',{exact:true})).toBeVisible();
   const result=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']).analyze();
   if(result.violations.length)failures.push({path:route,width,violations:result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target.join(' ')).slice(0,8)}))});
  }
 }
 expect(failures,JSON.stringify(failures,null,2)).toEqual([]);
});
test('keyboard skip and global search, no horizontal scroll on mobile',async({page})=>{
 await page.setViewportSize({width:320,height:844});
 await page.goto(base);
 await page.keyboard.press('Tab');
 await expect(page.getByRole('link',{name:'Skip to main content'})).toBeFocused();
 await page.keyboard.press('Enter');
 await page.getByLabel('Search every listing').fill('Ollama');
 await expect(page.getByRole('status').filter({hasText:'matching tools'})).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 await page.getByRole('button',{name:'Clear',exact:true}).click();
 await expect(page.getByLabel('Search every listing')).toBeFocused();
});

test('every sitemap page reflows at small and desktop widths and passes mobile axe',async({page})=>{
 test.setTimeout(220000);
 const {readFileSync}=await import('node:fs');
 const sitemap=readFileSync(new URL('../out/sitemap.xml',import.meta.url),'utf8');
 const links=[...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(match=>new URL(match[1]).pathname);
 const snapshot=JSON.parse(readFileSync(new URL('../data/github-metadata.json',import.meta.url),'utf8')) as {records:Record<string,{repo:string;default_branch:string|null;status:string}>};
 const byRepo=new Map(Object.values(snapshot.records).map(item=>[item.repo.toLowerCase(),item]));
 await page.route('https://api.github.com/repos/**/readme',route=>{
   const repo=new URL(route.request().url()).pathname.split('/').slice(2,4).join('/');
   const branch=byRepo.get(repo.toLowerCase())?.default_branch??'main';
   return route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({type:'file',encoding:'base64',size:Buffer.byteLength(fixture),content:Buffer.from(fixture).toString('base64'),path:'README.md',html_url:`https://github.com/${repo}/blob/${branch}/README.md`})});
 });
 const failures:{path:string;id:string;nodes:string[]}[]=[];
 for(const path of links){
   await page.setViewportSize({width:320,height:844});
   await page.goto(path);
   await expect(page.locator('h1')).toHaveCount(1);
   const tiny=await page.evaluate(()=>document.documentElement.scrollWidth);
   expect(tiny,path+' width 320').toBeLessThanOrEqual(321);
   await page.setViewportSize({width:1440,height:900});
   expect(await page.evaluate(()=>document.documentElement.scrollWidth),path+' width 1440').toBeLessThanOrEqual(1441);
   await page.setViewportSize({width:390,height:844});
   const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']).analyze();
   for(const violation of axe.violations)failures.push({path,id:violation.id,nodes:violation.nodes.map(n=>n.target.join(' ')).slice(0,5)});
 }
 expect(failures,JSON.stringify(failures,null,2)).toEqual([]);
 console.log(`All ${links.length} sitemap pages: ${links.length*2} reflow assertions and ${links.length} mobile axe scans.`);
});

test('text spacing and 200% root font scaling reflow; catalog is loaded only on demand',async({page})=>{
 test.setTimeout(60000);
 await page.setViewportSize({width:1280,height:900});
 let catalogRequests=0;
 page.on('request',request=>{if(new URL(request.url()).pathname===base+'catalog.json')catalogRequests++});
 await page.goto(base);
 expect(catalogRequests).toBe(0);
 await page.getByLabel('Search every listing').fill('Ollama');
 await expect(page.getByText('1 matching tools')).toBeVisible();
 expect(catalogRequests).toBe(1);
 await page.getByLabel('Search every listing').fill('MCP');
 await expect(page.getByRole('status').filter({hasText:'matching tools'})).toBeVisible();
 expect(catalogRequests).toBe(1);
 for(const route of ['', 'category/ai-agents/','tool/ollama/','contribute.html']){
   await page.goto(base+route);
   await page.setViewportSize({width:1280,height:900});
   await page.evaluate(()=>{const sheet=new CSSStyleSheet();sheet.replaceSync('html{font-size:200%!important}');document.adoptedStyleSheets=[...document.adoptedStyleSheets,sheet];});
   expect(await page.evaluate(()=>document.documentElement.scrollWidth),route+' 200% root font').toBeLessThanOrEqual(1281);
   await page.goto(base+route);
   await page.setViewportSize({width:390,height:844});
   await page.evaluate(()=>{const sheet=new CSSStyleSheet();sheet.replaceSync('*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}');document.adoptedStyleSheets=[...document.adoptedStyleSheets,sheet];});
   expect(await page.evaluate(()=>document.documentElement.scrollWidth),route+' text spacing').toBeLessThanOrEqual(391);
 }
 console.log('200% root font and WCAG text-spacing overrides checked on 4 critical pages; 0 catalog requests before search, 1 afterward.');
});
