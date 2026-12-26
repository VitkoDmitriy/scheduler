import { connect, createServer } from 'node:net';

// Stands for a COMMIT that is still on its way when the service dies. It holds back the COMMIT of
// the second start, also after its sender is gone. It lets it go when the next process has asked to
// raise the number of the owner, so that it arrives while the new owner waits for the lock on it.
// Every change holds this lock until its end, so the recovery cannot begin before.
//
// It also holds back the fourth start, but changes nothing for that one: the database gives up.
const TAKEOVER = 'update ownership set number';
let starts = 0;

/** As the protocol of PostgreSQL wants it: type, length without the type, text, end. */
function simpleQuery(statement: string): Buffer {
  const message = Buffer.from(`Q\0\0\0\0${statement}\0`);
  message.writeInt32BE(message.length - 1, 1);
  return message;
}

let releaseCommit: (() => void) | undefined;

createServer({ allowHalfOpen: true }, (client) => {
  const database = connect({ host: 'db', port: 5432 });
  let isSavingSecondStart = false;
  let isSavingFourthStart = false;
  let heldSince: number | undefined;
  let reason = 'no reason given';
  let isHolding = false;
  let isTakingOver = false;
  let isReleased = false;

  client.on('data', (data) => {
    if (data.includes('insert into attempts')) {
      starts += 1;
      isSavingSecondStart = starts === 2;
      isSavingFourthStart = starts === 4;
    } else if (isSavingFourthStart && data.includes('commit')) {
      isSavingFourthStart = false;
      heldSince = Date.now();
      return;
    } else if (isSavingSecondStart && data.includes('commit')) {
      isSavingSecondStart = false;
      isHolding = true;
      releaseCommit = () => {
        isReleased = true;
        database.end(data);
        console.log('commit released');
      };
      console.log('commit held');
      // Otherwise the database gives up after some seconds, before a slow machine has restarted
      // the service. From now on, only the next owner decides when the COMMIT arrives.
      database.write(simpleQuery('set local transaction_timeout = 0'));
      return;
    }
    if (data.includes(TAKEOVER)) isTakingOver = true;
    if (releaseCommit && data.includes(TAKEOVER)) {
      setTimeout(releaseCommit, 100);
      releaseCommit = undefined;
    }
    database.write(data);
  });
  // The database learns of the death of the service, as it would without the proxy. Otherwise the
  // dead one would stay the owner.
  for (const event of ['end', 'close']) {
    client.on(event, () => {
      if (!isHolding) database.destroy();
    });
  }
  client.on('close', () => {
    if (isHolding) console.log('sender gone');
  });
  // While the COMMIT is held, the only answer is the one to the proxy.
  database.on('data', (data) => {
    // The last message of the database before it closes a connection says why.
    if (heldSince)
      reason = /terminating connection due to [ \w]+/.exec(String(data))?.[0] ?? reason;
    if (isTakingOver && data.includes('UPDATE 1')) {
      isTakingOver = false;
      console.log('taken over');
    }
    if (!isHolding) client.write(data);
  });
  database.on('close', () => {
    if (heldSince) console.log(`connection ended after ${Date.now() - heldSince} ms: ${reason}`);
    if (isHolding && !isReleased) console.log('commit lost');
    client.destroy();
  });
  client.on('error', () => undefined);
  database.on('error', () => undefined);
}).listen(5432);
