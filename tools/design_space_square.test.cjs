const test = require('node:test');
const assert = require('node:assert/strict');
const prepare = require('./design_space_square.js');
function fixture() {
  const clicks = [], writes = [], nodes = {};
  function add(id, value) {
    const el = {tagName:'INPUT', type:'number', value, get valueAsNumber(){return Number(this.value)},
      getClientRects:()=>[1], closest:()=>null, getAttribute:()=>null,
      focus(){}, blur(){}, click(){clicks.push(id)}, dispatchEvent(e){writes.push([id,e.type])}};
    nodes[id] = [el];
    return el;
  }
  for (const name of ['Width','Height','XPosition','YPosition']) add('Toolbar-'+name+'-Input', 3);
  add('Canvas-MakeIt-Button');
  return {nodes, clicks, writes, defaultView:{Event}, querySelectorAll:s=>nodes[s.split('"')[1]] || []};
}
const size='size-selected-square-inches', pos='position-selected-square-inches';
test('inspect, size and position with no execution clicks', async()=>{
  const d=fixture();
  assert.equal((await prepare(d,'inspect'))['Canvas-MakeIt-Button'],1);
  assert.equal(d.writes.length,0);
  for (const stage of [size,pos]) assert.deepEqual((await prepare(d,stage)).after,[1,1]);
  assert.equal(d.writes.length,8);
  assert.deepEqual(d.clicks,[]);
});
test('reject unexpected selections and stages before edits', async()=>{
  for (const mode of ['missing','duplicate','rectangle','disabled','make']) {
    const d=fixture(), h=d.nodes['Toolbar-Height-Input'];
    if(mode==='missing') h.pop();
    if(mode==='duplicate') h.push(h[0]);
    if(mode==='rectangle') h[0].value=2;
    if(mode==='disabled') h[0].disabled=true;
    await assert.rejects(prepare(d,mode==='make'?mode:size));
    assert.deepEqual([d.clicks,d.writes],[[],[]]);
  }
});
test('detect UI rollback',async()=>{
  const d=fixture();
  d.nodes['Toolbar-Width-Input'][0].blur=function(){this.value=3};
  await assert.rejects(prepare(d,size), /persist/);
});
test('only click a uniquely named basic square, never guess a tile by index',async()=>{
  const d=fixture(), tiles=d.nodes['BasicShapes-Shape-Div@']=[];
  const tile={getClientRects:()=>[1], closest:()=>null, getAttribute:()=>null,
    textContent:'Square',click:()=>d.clicks.push('square')};
  tiles.push({...tile,textContent:'Rounded Square'});
  await assert.rejects(prepare(d,'insert-basic-square'));
  tiles.push(tile);
  await prepare(d,'insert-basic-square');
  tiles.push(tile);
  await assert.rejects(prepare(d,'insert-basic-square'));
  assert.deepEqual(d.clicks,['square']);
});
