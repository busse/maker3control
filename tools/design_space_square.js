// Design Space 10.17.106 Canvas helper. Loading this file performs no actions.
// Use on a scratch canvas only. Never presses Make, Continue, or Go.
async function prepareSquare(doc, stage) {
  const selector = id => '[data-test-id="' + id + '"]';
  const visible = el => el.getClientRects().length && !el.closest('[inert],[aria-hidden="true"]');
  const find = id => [...doc.querySelectorAll(selector(id))].filter(visible);
  function one(id) {
    const hits = find(id);
    if (hits.length !== 1 || hits[0].disabled || hits[0].getAttribute('aria-disabled') === 'true')
      throw Error('Expected one available control: ' + id);
    return hits[0];
  }
  const wait = () => new Promise(resolve => setTimeout(resolve, 100));
  const ids = ['Toolbar-Width-Input', 'Toolbar-Height-Input',
               'Toolbar-XPosition-Input', 'Toolbar-YPosition-Input'];
  if (stage === 'inspect') {
    return Object.fromEntries([...ids, 'SidebarLeft-BasicShapes-Anchor',
      'CanvasToolbarOperationType-DropdownTrigger-Button', 'Canvas-MakeIt-Button',
      'MatPreview-FooterCancel-Button'].map(id => [id, find(id).length]));
  }
  if (stage === 'insert-basic-square') {
    const tiles = () => [...doc.querySelectorAll('[data-test-id^="BasicShapes-Shape-Div@"]')]
      .filter(visible);
    if (!tiles().length) {
      one('SidebarLeft-BasicShapes-Anchor').click();
      for (let i = 0; i < 15 && !tiles().length; i++) await wait();
    }
    const squares = tiles().filter(tile => {
      const label = tile.getAttribute('aria-label') || tile.getAttribute('title') || tile.textContent;
      return label?.trim().toLowerCase() === 'square';
    });
    if (squares.length !== 1 || squares[0].disabled ||
        squares[0].getAttribute('aria-disabled') === 'true')
      throw Error('Select a single free square manually. No unique enabled Square tile found.');
    squares[0].click();
    return 'Square tile clicked. Verify the selection and inch units before sizing.';
  }
  if (!['size-selected-square-inches', 'position-selected-square-inches'].includes(stage))
    throw Error('Unknown stage');
  const pair = stage.startsWith('size-') ? ids.slice(0, 2) : ids.slice(2);
  if (pair.every(id => find(id).length === 0)) {
    one(stage.startsWith('size-') ? 'CanvasToolbar-Size-Button' : 'CanvasToolbar-Position-Button').click();
    for (let i = 0; i < 15 && !find(pair[0]).length; i++) await wait();
  }
  function field(id) {
    const el = one(id);
    if (el.tagName !== 'INPUT' || el.type !== 'number' || el.readOnly ||
        !Number.isFinite(el.valueAsNumber)) throw Error('Invalid number field: ' + id);
    return el;
  }
  const before = pair.map(id => field(id).valueAsNumber);
  if (stage.startsWith('size-') && (before[0] <= 0 || Math.abs(before[0] - before[1]) > 0.001))
    throw Error('Expected a square selection');
  for (const id of pair) {
    const el = field(id);
    if (el.valueAsNumber === 1) continue;
    el.focus();
    el.value = '1';
    for (const name of ['input', 'change'])
      el.dispatchEvent(new doc.defaultView.Event(name, {bubbles: true}));
    el.blur();
    await wait();
  }
  await wait();
  const after = pair.map(id => field(id).valueAsNumber);
  if (!after.every(n => n === 1)) throw Error('Check Canvas. Values did not persist.');
  return {stage, before, after};
}
if (typeof module !== 'undefined' && module.exports) module.exports = prepareSquare;
