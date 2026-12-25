import { connect, createServer } from 'node:net';

// Stands for a COMMIT that is still on its way when the service dies. It holds back the COMMIT of
// the second start, also after its sender is gone. It lets it go when the recovery of the next
// process has asked for the locks, so that it arrives while the recovery waits for them.
const RECOVERY = 'from schedules order by id for update';
let starts = 0;
let releaseCommit: (() => void) | undefined;

createServer({ allowHalfOpen: true }, (client) => {
  const database = connect({ host: 'db', port: 5432 });
  let isSavingSecondStart = false;
  let isHolding = false;
  let isReleased = false;

  client.on('data', (data) => {
    if (data.includes('insert into attempts')) {
      starts += 1;
      isSavingSecondStart = starts === 2;
    } else if (isSavingSecondStart && data.includes('commit')) {
      isSavingSecondStart = false;
      isHolding = true;
      releaseCommit = () => {
        isReleased = true;
        database.end(data);
        console.log('commit released');
      };
      console.log('commit held');
      return;
    }
    if (releaseCommit && data.includes(RECOVERY)) {
      setTimeout(releaseCommit, 100);
      releaseCommit = undefined;
    }
    database.write(data);
  });
  client.on('close', () => {
    if (!isHolding) database.destroy();
  });
  database.on('data', (data) => client.write(data));
  database.on('close', () => {
    // The database gives up a transaction that waits for too long.
    if (isHolding && !isReleased) console.log('commit lost');
    client.destroy();
  });
  client.on('error', () => undefined);
  database.on('error', () => undefined);
}).listen(5432);
