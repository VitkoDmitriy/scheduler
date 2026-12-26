import { connect, createServer } from 'node:net';

// Stands for a COMMIT that is still on its way when the service dies. It holds back the COMMIT of
// the second start, also after its sender is gone. It lets it go when the database has refused the
// next process to raise the number of the owner, because the lock on it is taken. Every change holds
// this lock until its end, so the recovery cannot begin before. If the number is raised without that,
// nobody has waited, and the log shows it.
//
// It also holds back the fourth start, but changes nothing for that one: the database gives up.
const TAKEOVER = 'update ownership set number';
/** The code of PostgreSQL for a lock that was not free in time. */
const LOCK_TIMEOUT = 'C55P03\0';
let starts = 0;

/** As the protocol of PostgreSQL wants it: type, length without the type, text, end. */
function simpleQuery(statement: string): Buffer {
  const message = Buffer.from(`Q\0\0\0\0${statement}\0`);
  message.writeInt32BE(message.length - 1, 1);
  return message;
}

/** Puts together what the network has split: only complete messages, as the database sent them. */
function messageReader(): (data: Buffer) => string[] {
  let rest: Buffer = Buffer.alloc(0);
  return (data) => {
    rest = Buffer.concat([rest, data]);
    const messages = [];
    while (rest.length >= 5 && rest.length > rest.readInt32BE(1)) {
      const end = rest.readInt32BE(1) + 1;
      messages.push(rest.toString('utf8', 0, end));
      rest = rest.subarray(end);
    }
    return messages;
  };
}

let releaseCommit: (() => void) | undefined;

createServer({ allowHalfOpen: true }, (client) => {
  const database = connect({ host: 'db', port: 5432 });
  let isSavingSecondStart = false;
  let isSavingFourthStart = false;
  let heldSince: number | undefined;
  let reason = 'no reason given';
  let isHolding = false;
  let holdingSince = NaN;
  let isSenderGone = false;
  let isTakingOver = false;
  let isReleased = false;
  const readMessages = messageReader();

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
      holdingSince = Date.now();
      releaseCommit = () => {
        releaseCommit = undefined;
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
    database.write(data);
  });
  // The database learns of the death of the service, as it would without the proxy. Otherwise the
  // dead one would stay the owner.
  for (const event of ['end', 'close']) {
    client.on(event, () => {
      if (!isHolding) database.destroy();
      else if (!isSenderGone) console.log(`sender gone after ${Date.now() - holdingSince} ms`);
      isSenderGone = true;
    });
  }
  // While the COMMIT is held, the only answer is the one to the proxy.
  database.on('data', (data) => {
    for (const message of readMessages(data)) {
      // The last message of the database before it closes a connection says why.
      if (heldSince) reason = /terminating connection due to [ \w]+/.exec(message)?.[0] ?? reason;
      if (!isTakingOver) continue;
      const isRefused = message.startsWith('E') && message.includes(LOCK_TIMEOUT);
      const isDone = message.startsWith('C') && message.includes('UPDATE 1');
      if (isDone) {
        isTakingOver = false;
        console.log('taken over');
      }
      if (releaseCommit && (isRefused || isDone)) {
        if (isRefused) console.log('takeover refused');
        releaseCommit();
      }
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
