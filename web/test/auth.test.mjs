// The login cookie's roles: client and admin cookies, an old role-less cookie, tampering, expiry, the admin switch.
import test from 'node:test';
import assert from 'node:assert/strict';
import { cookieValue, roleFrom, checkLogin, hmac, COOKIE } from '../api/_lib/auth.js';

const ENV = { DASH_USER: 'Client', DASH_PASS: 'c-pass', DASH_SECRET: 'test-secret', ADMIN_USER: 'team', ADMIN_PASS: 't-pass' };
const jar = v => `other=1; ${COOKIE}=${v}; x=y`;

test('client and admin cookies carry their role', async () => {
  assert.equal(await roleFrom(jar(await cookieValue('client', ENV)), ENV), 'client');
  assert.equal(await roleFrom(jar(await cookieValue('admin', ENV)), ENV), 'admin');
});

test('a cookie from before roles (<exp>.<sig>) still works, as a client', async () => {
  const exp = String(Math.floor(Date.now() / 1000) + 86400);
  const old = `${exp}.${await hmac(ENV.DASH_SECRET, exp)}`;        // exactly what the live middleware writes today
  assert.equal(await roleFrom(jar(old), ENV), 'client');
  assert.equal(await roleFrom(jar(`${exp}.admin.${old.split('.')[1]}`), ENV), null, 'its signature cannot be reused for admin');
});

test('tampering, expiry, other secrets and junk are refused', async () => {
  const c = await cookieValue('client', ENV);
  const [exp, , sig] = c.split('.');
  assert.equal(await roleFrom(jar(`${exp}.admin.${sig}`), ENV), null, 'client -> admin by editing the role');
  assert.equal(await roleFrom(jar(`${+exp + 1}.client.${sig}`), ENV), null, 'a longer expiry');
  assert.equal(await roleFrom(jar(c), { ...ENV, DASH_SECRET: 'other' }), null);
  const past = await cookieValue('client', ENV, Date.now() - 31 * 864e5);
  assert.equal(await roleFrom(jar(past), ENV), null, 'expired');
  for (const v of ['', 'x', 'a.b.c.d', '123.root.abc', `${exp}.client.`]) assert.equal(await roleFrom(jar(v), ENV), null, v);
  assert.equal(await roleFrom('', ENV), null);
});

test('admin cookies stop working when the admin login is removed or its password changes', async () => {
  const a = await cookieValue('admin', ENV);
  const { ADMIN_USER, ADMIN_PASS, ...noAdmin } = ENV;
  assert.equal(await roleFrom(jar(a), noAdmin), null);
  assert.equal(await roleFrom(jar(a), { ...ENV, ADMIN_PASS: 'new' }), null);
  assert.equal(await roleFrom(jar(await cookieValue('client', ENV)), noAdmin), 'client', 'client cookies are not affected');
  await assert.rejects(cookieValue('admin', noAdmin));
});

test('checkLogin: which login is which role', () => {
  assert.equal(checkLogin('team', 't-pass', ENV), 'admin');
  assert.equal(checkLogin(' TEAM ', 't-pass', ENV), 'admin', 'username: case and spaces do not matter');
  assert.equal(checkLogin('client', 'c-pass', ENV), 'client');
  assert.equal(checkLogin('team', 'c-pass', ENV), null);
  assert.equal(checkLogin('client', 'C-PASS', ENV), null, 'passwords are exact');
  const { ADMIN_USER, ADMIN_PASS, ...noAdmin } = ENV;
  assert.equal(checkLogin('team', 't-pass', noAdmin), null, 'no admin login without ADMIN_USER / ADMIN_PASS');
  assert.equal(checkLogin('client', 'c-pass', noAdmin), 'client');
});
