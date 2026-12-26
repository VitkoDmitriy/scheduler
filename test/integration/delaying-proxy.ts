import { connect, createServer } from 'node:net';
import { setTimeout as sleep } from 'node:timers/promises';

// Stands for a slow network between service and database. It holds back three messages, once each:
// the request for the lock of the first decision, the first result, and the answer to the COMMIT of
// the second start. After SIGUSR2, it holds back that first request until the service is stopping,
// instead of for a fixed time. It also holds back what every request for a history with limit=77
// reads.
const HOLD_MS = 2_500;
/** The service asks for one more. A parameter arrives as text, after its length in four bytes. */
const HELD_LIMIT = '\0\0\0\u000278';
let lockHold = (): Promise<unknown> => sleep(HOLD_MS);
process.once('SIGUSR2', () => {
  lockHold = async () => {
    while (!(await isStopping())) await sleep(20);
  };
});
const isStopping = () =>
  fetch('http://scheduler:3000/healthz')
    .then((answer) => answer.text())
    .then(
      (text) => text.includes('"stopping"'),
      () => false,
    );
let decisions = 0;
let starts = 0;
let results = 0;

createServer((client) => {
  const database = connect({ host: 'db', port: 5432 });
  let isLockRequested = false;
  let isSavingSecondStart = false;
  let answersFrom = Promise.resolve();
  let requestsFrom = Promise.resolve();

  client.on('data', (data) => {
    if (data.includes('from schedules where id = $1 for update')) {
      decisions += 1;
      if (decisions === 1) {
        console.log(`lock held back ${Date.now()}`);
        requestsFrom = requestsFrom
          .then(() => lockHold())
          .then(() => {
            console.log(`lock requested ${Date.now()}`);
            isLockRequested = true;
          });
      }
    }
    if (data.includes('update attempts') && data.includes('exit_code')) {
      results += 1;
      if (results === 1) {
        requestsFrom = requestsFrom
          .then(() => sleep(HOLD_MS))
          .then(() => {
            console.log(`result sent ${Date.now()}`);
          });
      }
    }
    if (data.includes('from occurrences') && data.includes(HELD_LIMIT)) {
      answersFrom = answersFrom.then(() => sleep(HOLD_MS));
    }
    if (data.includes('insert into attempts')) {
      starts += 1;
      isSavingSecondStart = starts === 2;
    } else if (isSavingSecondStart && data.includes('commit')) {
      isSavingSecondStart = false;
      answersFrom = answersFrom
        .then(() => sleep(HOLD_MS))
        .then(() => {
          console.log(`commit answered ${Date.now()}`);
        });
    }
    requestsFrom = requestsFrom.then(() => void database.write(data));
  });
  database.on('data', (data) => {
    if (isLockRequested) {
      isLockRequested = false;
      console.log(`lock ${data.includes('SELECT 1') ? 'granted' : 'not granted'} ${Date.now()}`);
    }
    answersFrom = answersFrom.then(() => void client.write(data));
  });
  client.on('close', () => database.destroy());
  database.on('close', () => client.destroy());
  client.on('error', () => undefined);
  database.on('error', () => undefined);
}).listen(5432);
