const clean=s=>String(s||'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
export const hasDate=r=>Boolean(r.libraryCopy||r.date||r.copies?.length||Object.keys(r.years||{}).length);
export const calendar=(r,library=true)=>(library?'https://webarchiveweb.wayback.bac-lac.canada.ca/*/':'https://web.archive.org/web/*/')+r.original;
export function searchKey(r) {
  return clean([r.title,r.host,r.original,...(r.aliases||[]),...(r.departments||[]),
    ...(r.groups||[]),r.date,r.libraryCopy?.date,...Object.keys(r.years||{}),...(r.copies||[]).map(c=>c.date)].join(' '));
}
export function filterRecords(records,query,group,state,dated='',lang='',story=''){
  const words=clean(query.replace(/^https?:\/\//i,'')).split(' ');
  const address=query.trim().replace(/^https?:\/\//i,'').replace(/^www\./i,'').split('#')[0];
  const domain=/^[\w.-]+\.[a-z]{2,}(?:[/?]|$)/i.test(address);
  return records.filter(r=>{
    if(group&&!(r.groups||[r.group]).includes(group))return false;
    if(state&&r.response.label!==state)return false;
    if(dated&&hasDate(r)!==(dated==='yes'))return false;
    if(lang&&!r.languages.includes(lang))return false;
    if(story&&r.story!==story)return false;
    if(domain){
      const host=address.split(/[/?]/)[0];
      const path=address.slice(host.length);
      const url=new URL(r.original);
      return (url.hostname===host.toLowerCase()||url.hostname.endsWith('.'+host.toLowerCase()))
        && (url.pathname+url.search).startsWith(path);
    }
    const key=r.key||searchKey(r);
    return words.every(word=>key.includes(word));
  });
}
