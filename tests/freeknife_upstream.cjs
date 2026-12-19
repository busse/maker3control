// Run only the pinned upstream device module. No serialport package is loaded.
const assert = require('node:assert/strict');
const {EventEmitter} = require('node:events');
const crypto = require('node:crypto');
const fs = require('node:fs');
const vm = require('node:vm');

const source = fs.readFileSync(process.argv[2]);
assert.equal(crypto.createHash('sha256').update(source).digest('hex'),
    '9109ed8194d68084a6067bd6349bf054e8327bf83167cc28386e741d3f07ba4e');
const {wide, transcript, cases} = JSON.parse(fs.readFileSync(0, 'utf8'));
let writes = 0;
class MockSerial extends EventEmitter {
    constructor(path) {
        super();
        assert.equal(path, 'memory-only');
    }
    write(packet) {
        const [request, reply] = transcript[writes++];
        assert.equal(packet.toString('hex'), request);
        const bytes = Buffer.from(reply, 'hex');
        // Deliver after FreeKnife queues its pending response, splitting the header.
        queueMicrotask(() => {
            this.emit('data', bytes.subarray(0, 1));
            this.emit('data', bytes.subarray(1));
        });
        return true;
    }
}

const upstream = {exports: {}};
const dependencies = new Map([
    ['events', {EventEmitter}], ['serialport', MockSerial], ['crypto', crypto],
]);
let next = 0;
vm.runInNewContext(source.toString('utf8'), {
    module: upstream, Buffer, console: {log() {}},
    Math: {floor: Math.floor, random: () => next++ / 256},
    require(name) {
        assert.ok(dependencies.has(name), 'unexpected upstream dependency');
        return dependencies.get(name);
    }
}, {filename: 'freeknife-upstream.js', timeout: 1000});

async function verify() {
    const device = new upstream.exports.UnofficialCricutDevice('memory-only', {
        key: 'ab'.repeat(32), useTwoByteLength: wide, log() {}
    });
    const states = [];
    device.on('statusChange', state => states.push(state));
    await device.handshake();
    assert.equal(writes, 4);
    assert.deepEqual(states, ['handshaking', 'ready']);
    assert.ok(device.sessionKey.equals(Buffer.alloc(32, 0x42)));
    for (const item of cases) {
        // Upstream implements only the host. Verify the simulated peer's bytes
        // independently before handing them to the real upstream receive path.
        const payload = item.name === 'GetStatus'
            ? Buffer.from(writes === 4 ? '600201' : '60fd1e', 'hex')
            : Buffer.from(item.value, 'hex').reverse();
        const width = wide ? 2 : 1;
        const clear = Buffer.alloc(16 * (1 + Math.floor((width + payload.length + 1) / 16)));
        clear[0] = payload.length;
        payload.copy(clear, width);
        clear[clear.length - 1] = clear.reduce((a, b) => a + b, 0) % 256;
        const header = Buffer.alloc(width);
        header.writeUIntBE(clear.length, 0, width);
        header[0] |= 128;
        const cipher = crypto.createCipheriv('aes-256-ecb', device.sessionKey, null);
        cipher.setAutoPadding(false);
        const packet = Buffer.concat([header, cipher.update(clear), cipher.final()]);
        assert.equal(packet.toString('hex'), transcript[writes][1]);
        assert.ok(device.decypherMsgIfApplicable(packet).equals(payload));
        const result = await device.sendCypheredRequest(item.name, {value: item.value});
        const actual = Buffer.isBuffer(result) ? result.toString('hex') : JSON.parse(JSON.stringify(result));
        assert.deepEqual(actual, item.expected);
    }
    assert.equal(writes, transcript.length);
    process.stdout.write('verified');
}
verify().catch(error => { console.error(error); process.exitCode = 1; });
