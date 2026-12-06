import test from 'node:test';import assert from 'node:assert/strict';import {filterRecords} from '../web/model.mjs';
test('Search matches original address and combines collection and response',()=>{
 const r={title:'National Council of Welfare',host:'www.ncw.gc.ca',original:'http://www.ncw.gc.ca/example',group:'Defunct resources',response:{label:'Check inconclusive'}};
 assert.equal(filterRecords([r],'NCW','Defunct resources','').length,1);assert.equal(filterRecords([r],'','Commission records','').length,0);
});

import {calendar,hasDate} from '../web/model.mjs';
test('names, departments and aliases combine across accents, case and punctuation',()=>{
 const r={title:'Québec',host:'old.gc.ca',original:'http://old.gc.ca/path',groups:['Canada'],languages:['French'],departments:['Example'],aliases:['Archives'],story:'visit',response:{label:'No live check'}};
 assert.equal(filterRecords([r],'quebec EXAMPLE archives','Canada','','calendar','French','visit').length,1);
 assert.equal(filterRecords([r],'https://old.gc.ca/path','','').length,1);
 assert.equal(filterRecords([r],'','','','yes').length,0);
 assert.equal(hasDate({...r,libraryCopy:{date:'2001-01-01'}}),true);
 assert.equal(calendar(r,false),'https://web.archive.org/web/*/http://old.gc.ca/path');
});
test('pasted addresses narrow the host and path while ignoring scheme, www and fragment',()=>{
 const rows=['canada.gc.ca/Home','canada.gc.ca/Other','notcanada.gc.ca/Home'].map(address=>({original:'http://'+address}));
 assert.deepEqual(filterRecords(rows,'https://www.CANADA.gc.ca/Home#top','',''),[rows[0]]);
 assert.equal(filterRecords(rows,'canada.gc.ca','','').length,2);
});
