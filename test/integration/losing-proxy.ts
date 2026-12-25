import { connect, createServer } from 'node:net';

// Stands for a network that fails without closing anything. The answer to the first lock of the
// migrations never arrives, and neither side learns when the other one closes its connection.
let isFirstLock = true;

createServer({ allowHalfOpen: true }, (client) => {
  const database = connect({ host: 'db', port: 5432, allowHalfOpen: true });
  let isLosing = false;
  client.on('data', (data) => {
    if (isFirstLock && data.includes('pg_advisory_xact_lock')) {
      isFirstLock = false;
      isLosing = true;
      console.log('withholding the answer to the lock');
    }
    database.write(data);
  });
  database.on('data', (data) => {
    if (!isLosing) client.write(data);
  });
  client.on('error', () => undefined);
  // The database is not there yet: refuse, as it would do itself.
  database.on('error', () => client.destroy());
}).listen(5432);
