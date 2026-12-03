import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const code=fs.readFileSync(new URL('../assets/site.js',import.meta.url),'utf8');
class Element {
  constructor(){this.events={};this.dataset={};this.attrs={};this.textContent='';this.value='';this.hidden=false;this.disabled=false;this.classes=new Set();this.classList={add:x=>this.classes.add(x),remove:x=>this.classes.delete(x),toggle:(x,v)=>v?this.classes.add(x):this.classes.delete(x)};}
  addEventListener(event,fn){this.events[event]=fn;}
  setAttribute(k,v){this.attrs[k]=v;}
  getAttribute(k){return this.attrs[k];}
  focus(){this.focused=true;}
}
function setup(fetch,path='/'){
  const menu=new Element(),nav=new Element(),form=new Element(),status=new Element(),submit=new Element(),search=new Element(),result=new Element(),card=new Element(),service=new Element();
  service.value='SEO';
  card.textContent='Meta Lead Campaign — From Start to Finish';
  form.id='enquiry';form.dataset.service='Meta Ads';form.querySelector=s=>s==='[role="status"]'?status:s==='[name="service"]'?service:submit;form.reportValidity=()=>true;form.reset=()=>{service.value='';form.resetCalled=true};submit.dataset.label='Send My Enquiry';
  const nodes={'[data-menu]':menu,'#primary-nav':nav,'[data-project-search]':search,'[data-search-result]':result};
  const document={querySelector:s=>nodes[s]||null,querySelectorAll:s=>s==='[data-enquiry]'?[form]:s==='[data-project]'?[card]:[],addEventListener:(event,fn)=>{document[event]=fn}};
  const window={matchMedia:()=>({matches:false,addEventListener:()=>{}}),location:{pathname:path}};
  vm.runInNewContext(code,{document,window,navigator:{},fetch,FormData:class {constructor(form){this.form=form}},console});
  return {menu,nav,form,status,submit,search,result,card,document,window};
}
let p=setup(async()=>({ok:false,headers:{get:()=> 'application/json'},json:async()=>({ok:false,message:'Delivery failed.'})}));
await p.form.events.submit({preventDefault(){}});
assert.equal(p.status.textContent,'Delivery failed.');assert.equal(p.submit.disabled,false);assert.equal(p.form.resetCalled,undefined);
assert.deepEqual(JSON.parse(JSON.stringify(p.window.dataLayer)),[{event:'form_error',form_type:'contact',error_category:'server'}]);
p.menu.events.click();assert.equal(p.menu.getAttribute('aria-expanded'),'true');assert(p.nav.classes.has('is-open'));
p.document.keydown({key:'Escape'});assert.equal(p.menu.getAttribute('aria-expanded'),'false');assert(p.menu.focused);
p.search.value='unmatched search';p.search.events.input();assert.equal(p.card.hidden,true);assert.match(p.result.textContent,/No projects/);
p.search.value='campaign  META';p.search.events.input();assert.equal(p.card.hidden,false);assert.equal(p.result.textContent,'1 project found');
p.card.textContent='Glisan AkbariSuper Speciality Hospital.';
p.search.value='Glisan Akbari Super Speciality Hospital';p.search.events.input();assert.equal(p.card.hidden,false);
p.search.value='  ';p.search.events.input();assert.equal(p.card.hidden,false);
p=setup(async()=>({ok:true,headers:{get:()=> 'application/json'},json:async()=>({ok:true})}));
await p.form.events.submit({preventDefault(){}});
assert.equal(p.form.resetCalled,true);assert.equal(p.window.dataLayer[0].event,'generate_lead');assert.equal(p.submit.disabled,false);
assert.deepEqual(JSON.parse(JSON.stringify(p.window.dataLayer)),[{event:'generate_lead',form_type:'contact',service_name:'seo'}]);
p.form.events.input();p.form.events.input();assert.equal(p.window.dataLayer.filter(e=>e.event==='form_start').length,1);
p=setup(async()=>({ok:true,headers:{get:()=> 'text/html'}}));
await p.form.events.submit({preventDefault(){}});assert.match(p.status.textContent,/unavailable/);
assert.deepEqual(JSON.parse(JSON.stringify(p.window.dataLayer)),[{event:'form_error',form_type:'contact',error_category:'unavailable'}]);
const link=(href,area)=>{const a=new Element();a.attrs.href=href;a.closest=s=>s==='a.btn[href]'?a:(area==='header'&&s==='.site-header')||(area==='hero'&&s==='.hero, .page-hero')?{}:null;return a;};
const click=(q,href,area)=>q.document.click({target:link(href,area)});
p=setup(async()=>({}),'/seo/');click(p,'/contact/','hero');click(p,'/contact/','header');click(p,'/services/','content');click(p,'/contact/','content');
assert.deepEqual(JSON.parse(JSON.stringify(p.window.dataLayer)),[{event:'cta_click',cta_id:'book_seo_consultation',cta_location:'hero',service_name:'seo'},{event:'cta_click',cta_id:'book_consultation',cta_location:'header',service_name:'seo'},{event:'cta_click',cta_id:'book_seo_consultation',cta_location:'content',service_name:'seo'}]);
p=setup(async()=>({}),'/projects/glisan-akbari-hospital/');click(p,'/contact/','content');
assert.deepEqual(JSON.parse(JSON.stringify(p.window.dataLayer)),[{event:'cta_click',cta_id:'discuss_website',cta_location:'content',service_name:'general'}]);
p=setup(async()=>({}),'/');p.document.click({target:{}});assert.equal(p.window.dataLayer,undefined);
console.log('PASS: enquiry success/failure paths, no false lead events, form_start/form_error/cta_click dataLayer events, submission recovery, navigation Escape handling, and project search.');
