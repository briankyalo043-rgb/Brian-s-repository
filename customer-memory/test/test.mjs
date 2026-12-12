import {PGlite} from '@electric-sql/pglite';
import fs from 'fs';
import assert from 'node:assert/strict';
const db=new PGlite();
for (const f of ['test/businesses_stub.sql','001_schema.sql','002_hardening.sql','003_save_preferences.sql'])
  await db.exec(fs.readFileSync(new URL('../'+f, import.meta.url),'utf8'));
const b=(await db.query('insert into businesses default values returning id')).rows[0].id;
const b2=(await db.query('insert into businesses default values returning id')).rows[0].id;
const c=(await db.query("insert into customers(business_id,phone) values($1,'+254712345678') returning id",[b])).rows[0].id;
const save=(prefs,biz=b)=>db.query('select save_preferences($1,$2,$3)',[biz,c,JSON.stringify({preferences:prefs})]);
const show=async (l,want)=>{
  const got=(await db.query("select category,preference_value v,source,confidence from customer_preferences order by 1,2")).rows.map(r=>`${r.category}=${r.v}(${r.confidence})`).join(', ');
  console.log(l,got);
  assert.equal(got,want,l);
};
const P=(category,value,source,confidence)=>({category,value,source,confidence});
await save([P('colour','black','purchase_history',0.85),P('fit','oversized','explicit_customer_request',0.98)]); await show('start:','colour=black(0.850), fit=oversized(0.980)');
await save([P('fit','slim','purchase_history',0.99),P('colour','white','purchase_history',0.6)]); await show('guess:','colour=black(0.850), colour=white(0.600), fit=oversized(0.980)');
await save([P('fit','slim','explicit_customer_request',0.9)]); await show('asked:','colour=black(0.850), colour=white(0.600), fit=slim(0.900)');
await assert.rejects(save([],b2),/customer not found/);
console.log('other business: rejected');
await db.query('delete from customers where id=$1',[c]);
const left=(await db.query('select (select count(*) from customer_preferences) p,(select count(*) from memory_events) m')).rows[0];
assert.deepEqual([Number(left.p),Number(left.m)],[0,0]);
console.log('after delete: nothing left');
