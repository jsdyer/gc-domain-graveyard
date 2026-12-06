import {el,node,link,option,source,fail,download} from './dom.mjs?v=2';
import {calendar,filterRecords,hasDate,searchKey} from './model.mjs?v=2';
const ids=['q','group','state','dated','lang','story'];
const count=n=>n.toLocaleString('en-CA');
const batch=24;
let data,shown=[],limit=batch;

function card(row){
 const c=node('article');
 c.append(node('small',row.groups.join(' · '),'kicker'),node('h3',row.title),node('p',row.original,'wrap address'));
 const notes=[row.departments.join(' · '),row.languages.join(', ')].filter(Boolean);
 if(notes.length)c.append(node('p',notes.join(' · '),'fine'));
 if(row.story){
   const story=data.stories.find(s=>s.id===row.story);
   c.append(link(story.title+' →','./then/#'+row.story));
   const dates=node('div',undefined,'links captures');
   for(const copy of row.copies)dates.append(link(copy.date,copy.url));
   c.append(node('p','Wayback copies · index checked '+data.reviewed,'fine'),dates);
 }
 if(row.libraryCopy)c.append(link('Open library copy · '+row.libraryCopy.date+' ↗',row.libraryCopy.url));
 if(row.lac){
   c.append(link('Open library copy · '+row.date+' ↗',row.lac));
   const details=node('details'), years=Object.values(row.years).sort((a,b)=>a.date.localeCompare(b.date));
   details.append(node('summary','Additional Wayback years ('+years.length+')'));
   if(years.length){
     const ul=node('ul');
     for(const r of years){const li=node('li');li.append(link(r.date+' ↗',r.url));ul.append(li)}
     details.append(ul);
   }else details.append(node('p',row.cdx_checked?'No additional dates were returned for this exact address.':'The additional archive index could not be checked.'));
   if(row.cdx_checked)details.append(node('small','Additional index last checked '+row.cdx_checked));
   c.append(details);
 }
 const calendars=node('div',undefined,'links calendars');
 calendars.append(link('Canadian archive calendar ↗',calendar(row)),link('Wayback calendar ↗',calendar(row,false)));
 c.append(calendars,node('small',row.response.label+(row.response.code?' · HTTP '+row.response.code:''),'fine'));
 return c;
}

function draw(append=false){
 const cards=el('cards');
 if(!append)cards.replaceChildren();
 const next=shown.slice(cards.children.length,limit).map(card);
 cards.append(...next);
 if(!shown.length)cards.append(node('p','No resources match. Clear filters or try a shorter name.','empty'));
 el('summary').textContent='Showing '+count(Math.min(shown.length,limit))+' of '+count(shown.length)+' matching addresses. '+count(shown.filter(hasDate).length)+' have a dated link here. The download includes every match.';
 el('more').hidden=limit>=shown.length;
 el('csv').disabled=!shown.length;
 if(append&&next.length){next[0].tabIndex=-1;next[0].focus();}
}
function render(){
 shown=filterRecords(data.records,...ids.map(id=>el(id).value));
 limit=batch;
 draw();
 const u=new URL(location.href);
 for(const id of ids){
   const v=el(id).value;
   if(v)u.searchParams.set(id,v);else u.searchParams.delete(id);
 }
 history.replaceState(null,'',u);
}
async function start(){
 data=await source();
 for(const r of data.records)r.key=searchKey(r);
 for(const [id,values] of [
   ['group',data.records.flatMap(r=>r.groups)],
   ['lang',data.records.flatMap(r=>r.languages)],
   ['state',data.records.map(r=>r.response.label)]]){
   for(const name of [...new Set(values)].sort())option(id,name,name);
 }
 for(const s of data.stories)option('story',s.id,s.title);
 const p=new URLSearchParams(location.search);
 for(const id of ids){
   const control=el(id);
   if(id==='q'||[...control.options].some(o=>o.value===p.get(id)))control.value=p.get(id)||'';
   control.addEventListener(id==='q'?'input':'change',render);
 }
 for(const [name,url] of Object.entries(data.collections)){
   const li=node('li'),n=data.records.filter(r=>r.groups.includes(name)).length;
   li.append(link(name,'?group='+encodeURIComponent(name)+'#search'),' · '+count(n)+' addresses · ',link('Library catalogue ↗',url));
   el('collections').append(li);
 }
 el('status').textContent=count(data.records.length)+' addresses · '+count(new Set(data.records.map(r=>r.host)).size)+' hostnames · Catalogue checked '+data.retrieved;
 el('clear').onclick=()=>{for(const id of ids)el(id).value='';render();el('q').focus()};
 el('more').onclick=()=>{limit+=batch;draw(true)};
 el('csv').onclick=()=>download('archived-web-addresses.csv',
   ['Resource','Collection','Original URL','Library copy date','Library replay','Response','Additional years','Department','Language','Canadian calendar','Wayback calendar','Dated Wayback replays','Catalogue checked','Additional index checked','Guided visit checked'],
   shown.map(r=>[r.title,r.groups.join(' | '),r.original,r.date||r.libraryCopy?.date,r.lac||r.libraryCopy?.url,r.response.label,Object.keys(r.years).sort().join(' '),r.departments.join(' | '),r.languages.join(', '),calendar(r),calendar(r,false),[...r.copies,...Object.values(r.years)].map(c=>c.url).join(' | '),data.retrieved,r.cdx_checked,r.story?data.reviewed:'']));
 render();
}
start().catch(fail);
